[English](README.md) · **Français**

# nordic-baltic-screen-awards v0.1.0

`nb_screen_awards` rapproche les données publiques relatives aux aides et incitations
fiscales accordées aux œuvres cinématographiques et audiovisuelles par les organismes
officiels des pays nordiques et baltes ainsi que par Eurimages (2020–2026), et en contrôle
la cohérence. Version 0.1.0.

**Auteur :** Sergei Bondarev · Kulturell Fredsstrategi Bondarev Nordic Lab (Helsinki, Finland · Business ID 3560780-6 · ORCID https://orcid.org/0009-0001-6912-7216)

**Licence :** MIT pour le code logiciel ([LICENSE](LICENSE)) et Creative Commons Attribution 4.0 International (`CC-BY-4.0`) pour les tables compilées, les rapprochements inter-programmes et la documentation ([LICENSE-DATA](LICENSE-DATA)).

## Objet

- Trois tables sont fournies : un échantillon pilote de 128 enregistrements d'aides assortis
  des numéros d'immatriculation des sociétés (`pilot_r3.csv`), 408 lignes relevées sur des
  listes officielles d'attribution (`captures_r2.csv`) et les 40 projets figurant dans au
  moins deux programmes (`joins_r2_multi.csv`).
- Le contrôle porte sur la structure, les stades de la procédure, les devises et les
  identifiants des sociétés : Y-tunnus finlandais (modulo 11), organisationsnummer suédois
  (algorithme de Luhn), organisasjonsnummer norvégien (modulo 11), numéro CVR danois
  (modulo 11) ; contrôle de format pour l'Estonie, la Lettonie, la Lituanie et l'Islande.
- Les enregistrements sont regroupés par projet selon le titre normalisé, sans
  rapprochement approximatif ; les titres alternatifs entre parenthèses valent alias. Chaque
  programme n'est compté qu'une fois par projet : un engagement et un versement de la même
  aide ne sont jamais additionnés ; une même aide publiée par plusieurs coproducteurs est
  comptée une seule fois ; les tranches expressément identifiées sont additionnées ; seuls les
  derniers états d'une même décision sont retenus ; tout autre ensemble de montants distincts
  donne lieu à une fourchette (plancher et plafond) ; les devises ne sont jamais additionnées.

## Utilisation

Python 3.10 à 3.14, bibliothèque standard uniquement, sans accès au réseau.

```
python3 -m nb_screen_awards validate
python3 -m nb_screen_awards stats
python3 -m nb_screen_awards clusters --min-programmes 3
python3 -m nb_screen_awards company-lookup "Zentropa Sweden"
python3 -m nb_screen_awards check-id FI 3560780-6
python3 -m nb_screen_awards export-csv clusters --out clusters.csv
python3 -m unittest discover -s tests -t .
```

## Couverture des registres (126 lignes comportant une société)

Numéro lu dans le registre officiel des sociétés : 104 sur 126 (82,5 %) ; 106 en admettant
deux variantes orthographiques ; 115 en ajoutant les numéros publiés par l'organisme
attributaire lui-même et une correspondance tenue en réserve (dénomination divergente). Les
vérifications suédoises (VIES de l'Union européenne) et lettone (registre des entreprises,
données ouvertes) ont été effectuées le 18 décembre 2026 sur le poste de l'auteur. Les codes
lituaniens issus d'un index secondaire sont qualifiés `secondary_index_unconfirmed_jar_http500`
et ne valent pas confirmation par le registre. Deux des 128 lignes ne désignent aucune société.

## Limites

- Les montants sont reproduits tels que publiés. Une décision d'attribution n'est pas un
  versement ; une aide paneuropéenne est accordée à la coproduction dans son ensemble.
- Plusieurs listes n'indiquent pas la devise ; les tables précisent les cas où elle est déduite.
- Islande : les lignes d'aides proviennent exclusivement des listes publiées par le Centre
  islandais du cinéma (Kvikmyndamiðstöð Íslands) et par Eurimages. Les numéros
  d'immatriculation islandais (Skatturinn) ne figurent pas dans les données fournies, les
  conditions d'utilisation de l'API Skatturinn v1.0 (27 avril 2026) interdisant l'extraction
  massive, la redistribution et la publication sous forme de jeu de données. Aucune donnée n'a
  été extraite de l'API Skatturinn.
- La couverture est partielle par construction.
