# Code Sentinel Data Factory: program passport and generator catalogue

**Read the program passport first.** The [passport PDF](Code_Sentinel_Data_Factory_Passport_EN.pdf) (79 pages) is the manual and the specification of the program. It lists every one of the 39 generators with its equations, parameters, output tables, build time and how closely it reproduces the published delivery.

**Program page, free demonstration version and licences:** https://sentineldata.com.ua/generators

This page holds documentation: the passport and a catalogue of the generators. The program itself is not attached and is downloaded from the program page.

Archived copy with DOI: https://doi.org/10.5281/zenodo.25666497

## What the program does

Code Sentinel Data Factory builds synthetic clinical datasets on the user's own Windows computer. Each of its 39 generators runs its own mathematical model. The models are systems of ordinary differential equations, pharmacokinetic compartment models, Markov chains, survival models and stochastic simulation. No patient records are used as input to a build, and nothing is sent over the network.

A build writes tables in parquet and csv together with a signed run record, csdf_run_report.json. The record stores the settings, the library versions and the SHA-256 of each data file, so anyone can check later whether the files were changed. A command line interface (csdf list, info, run, verify) covers the same work as the window.

## Subject areas

| Area | Generators |
|---|---|
| Military medicine | 9 |
| Pharmacokinetics and dosing | 7 |
| Genetic and neurodegenerative disease | 5 |
| Critical care | 3 |
| Oncology | 3 |
| Space medicine | 3 |
| Financial and administrative | 3 |
| Infection and antimicrobial resistance | 2 |
| Metabolic and endocrine | 2 |
| Hematology | 1 |
| Pharmacology | 1 |

The file [generator_catalogue.csv](generator_catalogue.csv) gives the name, area and short description of each one. 33 generators have adjustable settings.

## Examples

- Alzheimer Twin Trajectory Model: 10,000 subjects over 25 years, one natural history and 27 treatment scenarios per subject under common random numbers.
- Hospital Resistance Counterfactual Engine: emergence of antibiotic resistance on a ward under alternative treatment policies.
- Perioperative Crisis Simulator: malignant hyperthermia arising from a calcium release cascade coupled to a cardiovascular model.
- Procure-to-Pay Ledger Builder: hospital purchase orders, receipts, payments and recovery cycles.

## Reproducibility

The same seed and the same settings give the same tables on the same system. Against the published deliveries, 28 generators match bit for bit, 3 match on part of the cohort, 5 match statistically and 3 were compared separately. In the six PyTorch generators the values depend on the torch version and the graphics card.

## Requirements

Windows 10 or 11, 64-bit. Python 3.11 and the libraries are bundled. A graphics card is not required. PyTorch is an optional download used by six generators, which run faster on NVIDIA with CUDA. The interface is available in English, German, French and Russian.

## Demonstration version

The demo contains all 39 generators and needs no licence. Size parameters are limited to 200 (some generators produce more rows, see section 11 of the passport). Commercial use of the demo and of its output is prohibited. The file is not digitally signed, so Windows SmartScreen may show a warning about an unknown publisher. Download it only from sentineldata.com.ua.

## Status and licences

Version 1.0 is in final testing. Licence sales open on release: commercial and academic licences, one computer, perpetual. Prices are published on sentineldata.com.ua. Builds with selected generators only are quoted on request.

## Limits of the data

All output is model generated. It is not patient data and not clinical evidence, and must not be used for decisions about real patients.

## Citation

Code Sentinel Data, Chekerskyi, M. (2026). Code Sentinel Data Factory: program passport and generator catalogue (version 1.0). Zenodo. https://doi.org/10.5281/zenodo.25666497

Contact: code@sentineldata.com.ua
