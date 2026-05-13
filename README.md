# OW Object Vergelijker

Deze applicatie vergelijkt OW-objecten tussen twee ZIP-bestanden en genereert een selectieve kopie van relevante objecten.

## Functionaliteiten

- **Vergelijking**: Vergelijkt OW-objecten tussen twee ZIP-bestanden
- **Categorisering**: Categoriseert objecten in vier groepen:
  - **Beëindigen**: Objecten die alleen in ZIP1 voorkomen
  - **Toevoegen**: Objecten die alleen in ZIP2 voorkomen  
  - **Gewijzigd**: Objecten die in beide ZIPs voorkomen maar verschillend zijn
  - **Ongewijzigd**: Objecten die identiek zijn (worden overgeslagen)
- **Selectieve Kopie**: Kopieert alleen relevante objecten naar georganiseerde output map
- **XML Modificatie**: Voegt `<status>beëindigen</status>` toe aan beëindigde objecten
- **Rapportage**: Genereert gedetailleerd rapport van de verwerking

## Installatie

1. Installeer Python 3.7 of hoger
2. Installeer dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Gebruik

### Command Line Interface

```bash
python ow_processor.py zip1.zip zip2.zip output_directory
```

Optioneel rapport opslaan:
```bash
python ow_processor.py zip1.zip zip2.zip output_directory --report-file rapport.txt
```

### Grafische Interface

```bash
python ow_processor_gui.py
```

## Output Structuur

```
output_directory/
├── beëindigen/
│   ├── object1.xml
│   └── object2.xml
├── gewijzigd/
│   ├── object3.xml
│   └── object4.xml
└── toevoegen/
    ├── object5.xml
    └── object6.xml
```

## Rapport

Het rapport bevat:
- Samenvatting van verwerkte objecten
- Gedetailleerde uitbreiding per categorie
- Lijst van object IDs per categorie
- Output directory informatie

## Configuratie

Pas indien nodig de XML namespace aan in `ow_processor.py`:
```python
self.namespace = {'ow': 'http://www.geonovum.nl/ow'}
```

## Ondersteunde Bestandsformaten

- ZIP bestanden met XML bestanden
- OW XML bestanden met `<owObject>` elementen
- Objecten met `<identificatie>` elementen

## Foutafhandeling

- Automatische cleanup van tijdelijke bestanden
- Uitgebreide logging
- Gebruiksvriendelijke foutmeldingen
- Graceful handling van corrupte bestanden

## Voorbeelden

### Basis gebruik
```bash
# Vergelijk twee ZIP bestanden
python ow_processor.py oude_data.zip nieuwe_data.zip resultaten/

# Met rapport opslaan
python ow_processor.py oude_data.zip nieuwe_data.zip resultaten/ --report-file vergelijking_rapport.txt
```

### GUI gebruik
1. Start de GUI: `python ow_processor_gui.py`
2. Selecteer het eerste ZIP bestand
3. Selecteer het tweede ZIP bestand  
4. Kies een output directory
5. Klik op "Start Verwerking"
6. Bekijk het rapport in de applicatie

## Technische Details

### Workflow
1. **Extractie**: ZIP bestanden worden uitgepakt naar tijdelijke directories
2. **Parsing**: XML bestanden worden geparsed en OW objecten geëxtraheerd
3. **Vergelijking**: Objecten worden vergeleken op basis van identificatie en content
4. **Categorisering**: Objecten worden ingedeeld in vier categorieën
5. **Kopie**: Relevante objecten worden gekopieerd naar output directory
6. **Rapportage**: Gedetailleerd rapport wordt gegenereerd
7. **Cleanup**: Tijdelijke bestanden worden opgeruimd

### XML Modificatie
Voor objecten gemarkeerd als "beëindigen" wordt automatisch een `<status>beëindigen</status>` element toegevoegd voor het `<identificatie>` element.

### Performance
- Ondersteunt grote ZIP bestanden
- Efficiënte XML parsing met lxml
- Parallel processing waar mogelijk
- Automatische geheugen cleanup

## Troubleshooting

### Veelvoorkomende problemen

**"ZIP bestand niet gevonden"**
- Controleer of het bestandspad correct is
- Zorg dat het bestand bestaat en toegankelijk is

**"XML parsing fout"**
- Controleer of de XML bestanden geldig zijn
- Pas indien nodig de namespace aan in de code

**"Geen objecten gevonden"**
- Controleer of de XML bestanden `<owObject>` elementen bevatten
- Controleer of de objecten `<identificatie>` elementen hebben

### Logging
De applicatie genereert uitgebreide logs. Bekijk de console output voor gedetailleerde informatie over het verwerkingsproces.

## Licentie

Deze applicatie is ontwikkeld voor intern gebruik. Neem contact op voor vragen over gebruik en distributie. 