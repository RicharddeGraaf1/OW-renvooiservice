import zipfile
import xml.etree.ElementTree as ET
import os
import shutil
from pathlib import Path
from typing import Dict, List, Tuple, Set
from dataclasses import dataclass
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class OWObject:
    """Represents an OW object with its identification and content"""
    id: str
    content: str
    source_file: str
    status: str = None

class ZIPProcessor:
    """Handles ZIP file extraction and XML parsing"""
    
    def __init__(self):
        self.namespace = {'ow': 'http://www.geonovum.nl/ow'}  # Adjust namespace as needed
    
    def extract_ow_files(self, zip_path: str) -> List[str]:
        """Extract OW files from ZIP archive"""
        extracted_files = []
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Extract all files to a temporary directory
                temp_dir = f"temp_extract_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                zip_ref.extractall(temp_dir)
                
                # Find all XML files (assuming OW files are XML)
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        if file.endswith('.xml'):
                            file_path = os.path.join(root, file)
                            extracted_files.append(file_path)
                
                logger.info(f"Extracted {len(extracted_files)} XML files from {zip_path}")
                return extracted_files
                
        except Exception as e:
            logger.error(f"Error extracting ZIP file {zip_path}: {e}")
            return []
    
    def parse_xml_files(self, file_list: List[str]) -> List[OWObject]:
        """Parse XML files and extract OW objects"""
        objects = []
        
        for file_path in file_list:
            try:
                tree = ET.parse(file_path)
                root = tree.getroot()
                
                # Find all OW objects in the XML
                # Adjust the XPath based on your XML structure
                ow_objects = root.findall('.//owObject', self.namespace)
                
                for obj in ow_objects:
                    # Extract identification
                    identificatie_elem = obj.find('.//identificatie', self.namespace)
                    if identificatie_elem is not None:
                        obj_id = identificatie_elem.text.strip()
                        
                        # Get the full XML content of this object
                        obj_content = ET.tostring(obj, encoding='unicode')
                        
                        ow_object = OWObject(
                            id=obj_id,
                            content=obj_content,
                            source_file=file_path
                        )
                        objects.append(ow_object)
                
                logger.info(f"Parsed {len(ow_objects)} objects from {file_path}")
                
            except Exception as e:
                logger.error(f"Error parsing XML file {file_path}: {e}")
                continue
        
        return objects

class ContentComparator:
    """Compares object content to determine if objects are identical"""
    
    def compare_object_content(self, obj1_content: str, obj2_content: str) -> bool:
        """Compare two object contents and return True if identical"""
        # Normalize XML content for comparison (remove whitespace differences)
        def normalize_xml(xml_str):
            # Parse and re-serialize to normalize formatting
            try:
                root = ET.fromstring(xml_str)
                return ET.tostring(root, encoding='unicode')
            except:
                return xml_str.strip()
        
        normalized1 = normalize_xml(obj1_content)
        normalized2 = normalize_xml(obj2_content)
        
        return normalized1 == normalized2

class ObjectComparator:
    """Compares objects between two ZIP files and categorizes them"""
    
    def __init__(self):
        self.content_comparator = ContentComparator()
    
    def compare_identifications(self, objects1: List[OWObject], objects2: List[OWObject]) -> Dict[str, List[OWObject]]:
        """Compare objects and categorize them"""
        
        # Create dictionaries for easy lookup
        dict1 = {obj.id: obj for obj in objects1}
        dict2 = {obj.id: obj for obj in objects2}
        
        # Get all unique IDs
        all_ids = set(dict1.keys()) | set(dict2.keys())
        
        categorized = {
            'beëindigen': [],
            'toevoegen': [],
            'gewijzigd': [],
            'ongewijzigd': []
        }
        
        for obj_id in all_ids:
            obj1 = dict1.get(obj_id)
            obj2 = dict2.get(obj_id)
            
            if obj1 and not obj2:
                # Object only in ZIP1
                obj1.status = 'beëindigen'
                categorized['beëindigen'].append(obj1)
                
            elif obj2 and not obj1:
                # Object only in ZIP2
                obj2.status = 'toevoegen'
                categorized['toevoegen'].append(obj2)
                
            elif obj1 and obj2:
                # Object in both ZIPs - check if content is identical
                if self.content_comparator.compare_object_content(obj1.content, obj2.content):
                    obj1.status = 'ongewijzigd'
                    categorized['ongewijzigd'].append(obj1)
                else:
                    obj2.status = 'gewijzigd'
                    categorized['gewijzigd'].append(obj2)
        
        return categorized

class XMLModifier:
    """Modifies XML content for terminated objects"""
    
    def add_termination_status(self, xml_content: str) -> str:
        """Add <status>beëindigen</status> before <identificatie> element"""
        try:
            root = ET.fromstring(xml_content)
            
            # Find the identificatie element
            identificatie_elem = root.find('.//identificatie')
            if identificatie_elem is not None:
                # Create status element
                status_elem = ET.Element('status')
                status_elem.text = 'beëindigen'
                
                # Insert status before identificatie
                parent = identificatie_elem.getparent()
                if parent is not None:
                    # Find the index of identificatie element
                    index = list(parent).index(identificatie_elem)
                    parent.insert(index, status_elem)
                else:
                    # If no parent found, insert at the beginning of root
                    root.insert(0, status_elem)
                
                return ET.tostring(root, encoding='unicode')
            
        except Exception as e:
            logger.error(f"Error modifying XML content: {e}")
        
        return xml_content

class SelectiveCopier:
    """Handles selective copying of objects to output directory"""
    
    def __init__(self):
        self.xml_modifier = XMLModifier()
    
    def copy_objects_by_status(self, categorized_objects: Dict[str, List[OWObject]], output_dir: str):
        """Copy objects to organized output directory structure"""
        
        # Create output directory structure
        for status in ['beëindigen', 'gewijzigd', 'toevoegen']:
            status_dir = os.path.join(output_dir, status)
            os.makedirs(status_dir, exist_ok=True)
        
        copied_count = 0
        
        for status, objects in categorized_objects.items():
            if status == 'ongewijzigd':
                continue  # Skip unchanged objects
            
            status_dir = os.path.join(output_dir, status)
            
            for obj in objects:
                try:
                    # Generate filename based on object ID
                    filename = f"{obj.id}.xml"
                    file_path = os.path.join(status_dir, filename)
                    
                    # Modify content if object is being terminated
                    content = obj.content
                    if status == 'beëindigen':
                        content = self.xml_modifier.add_termination_status(content)
                    
                    # Write to file
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    copied_count += 1
                    logger.info(f"Copied {obj.id} to {status}/{filename}")
                    
                except Exception as e:
                    logger.error(f"Error copying object {obj.id}: {e}")
        
        return copied_count

class ReportGenerator:
    """Generates reports about the processing results"""
    
    def generate_report(self, categorized_objects: Dict[str, List[OWObject]], 
                       copied_count: int, output_dir: str) -> str:
        """Generate a comprehensive report"""
        
        report = []
        report.append("=" * 60)
        report.append("OW OBJECT VERGELIJKING RAPPORT")
        report.append("=" * 60)
        report.append(f"Rapport gegenereerd op: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Summary statistics
        report.append("SAMENVATTING:")
        report.append("-" * 20)
        total_objects = sum(len(objects) for objects in categorized_objects.values())
        report.append(f"Totaal aantal objecten verwerkt: {total_objects}")
        report.append(f"Aantal objecten gekopieerd: {copied_count}")
        report.append(f"Aantal objecten overgeslagen (ongewijzigd): {len(categorized_objects['ongewijzigd'])}")
        report.append("")
        
        # Detailed breakdown
        report.append("GEDETAILLEERDE UITSPLITSING:")
        report.append("-" * 30)
        
        for status, objects in categorized_objects.items():
            count = len(objects)
            if status == 'ongewijzigd':
                report.append(f"{status.capitalize()}: {count} objecten (overgeslagen)")
            else:
                report.append(f"{status.capitalize()}: {count} objecten")
                
                # List object IDs for non-unchanged categories
                if objects:
                    report.append("  Object IDs:")
                    for obj in objects[:10]:  # Show first 10
                        report.append(f"    - {obj.id}")
                    if len(objects) > 10:
                        report.append(f"    ... en {len(objects) - 10} meer")
                report.append("")
        
        # Output directory information
        report.append("OUTPUT INFORMATIE:")
        report.append("-" * 20)
        report.append(f"Output directory: {output_dir}")
        report.append("Mapstructuur:")
        for status in ['beëindigen', 'gewijzigd', 'toevoegen']:
            status_dir = os.path.join(output_dir, status)
            if os.path.exists(status_dir):
                file_count = len([f for f in os.listdir(status_dir) if f.endswith('.xml')])
                report.append(f"  {status}/: {file_count} bestanden")
        
        report.append("")
        report.append("=" * 60)
        
        return "\n".join(report)

class OWProcessor:
    """Main processor class that orchestrates the entire workflow"""
    
    def __init__(self):
        self.zip_processor = ZIPProcessor()
        self.object_comparator = ObjectComparator()
        self.selective_copier = SelectiveCopier()
        self.report_generator = ReportGenerator()
    
    def process_zip_files(self, zip1_path: str, zip2_path: str, output_dir: str) -> str:
        """Main processing method"""
        
        logger.info("Starting OW object comparison process")
        
        # Step 1: Extract and parse ZIP files
        logger.info("Extracting and parsing ZIP file 1...")
        files1 = self.zip_processor.extract_ow_files(zip1_path)
        objects1 = self.zip_processor.parse_xml_files(files1)
        
        logger.info("Extracting and parsing ZIP file 2...")
        files2 = self.zip_processor.extract_ow_files(zip2_path)
        objects2 = self.zip_processor.parse_xml_files(files2)
        
        # Step 2: Compare and categorize objects
        logger.info("Comparing and categorizing objects...")
        categorized_objects = self.object_comparator.compare_identifications(objects1, objects2)
        
        # Step 3: Copy objects selectively
        logger.info("Copying objects to output directory...")
        copied_count = self.selective_copier.copy_objects_by_status(categorized_objects, output_dir)
        
        # Step 4: Generate report
        logger.info("Generating report...")
        report = self.report_generator.generate_report(categorized_objects, copied_count, output_dir)
        
        # Cleanup temporary files
        self._cleanup_temp_files(files1 + files2)
        
        logger.info("Processing completed successfully")
        return report
    
    def _cleanup_temp_files(self, temp_files: List[str]):
        """Clean up temporary extracted files"""
        for file_path in temp_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    # Also remove empty directories
                    dir_path = os.path.dirname(file_path)
                    if os.path.exists(dir_path) and not os.listdir(dir_path):
                        os.rmdir(dir_path)
            except Exception as e:
                logger.warning(f"Could not cleanup temp file {file_path}: {e}")

def main():
    """Main function for command line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Vergelijk OW objecten tussen twee ZIP bestanden')
    parser.add_argument('zip1', help='Pad naar eerste ZIP bestand')
    parser.add_argument('zip2', help='Pad naar tweede ZIP bestand')
    parser.add_argument('output', help='Output directory voor resultaten')
    parser.add_argument('--report-file', help='Pad naar rapport bestand (optioneel)')
    
    args = parser.parse_args()
    
    # Validate input files
    if not os.path.exists(args.zip1):
        print(f"Fout: ZIP bestand 1 niet gevonden: {args.zip1}")
        return
    
    if not os.path.exists(args.zip2):
        print(f"Fout: ZIP bestand 2 niet gevonden: {args.zip2}")
        return
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    # Process files
    processor = OWProcessor()
    try:
        report = processor.process_zip_files(args.zip1, args.zip2, args.output)
        
        # Print report to console
        print(report)
        
        # Save report to file if specified
        if args.report_file:
            with open(args.report_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\nRapport opgeslagen in: {args.report_file}")
            
    except Exception as e:
        logger.error(f"Error during processing: {e}")
        print(f"Fout tijdens verwerking: {e}")

if __name__ == "__main__":
    main() 