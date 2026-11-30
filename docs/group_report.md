# Group Report
Amarachi, Diana, Paige, Yash

## Project Overview

This project is Team 3's implementation of the CS 430 Multi-Source Robotic Grasping Database project at Truman State University. Our goal is to design and implement a relational MySQL database that organizes robotic grasping data from the BODex dataset.

The database is designed to store information about robotic hands, objects, grasp configurations, simulation metrics, validity checks, dataset sources, and data provenance. It follows the project's requirements for a normalized relational design (Third Normal Form, or 3NF), using primary keys, foreign keys, unique constraints, and appropriate data types to maintain data integrity and consistency.

The overall purpose of our work is to create a reliable, structured, and extensible database that can eventually integrate Team 3's assigned robotic grasping data with the databases developed by the other project teams. By following the shared database contract, our implementation supports consistent data storage, validation, querying, and standardized research exports across all eight teams.

The completed implementation includes:
- ETL pipeline: Developed Python extraction, transformation, and loading scripts to process the original BODex files and insert their information into MySQL.
- Full database import: Processed all 9,552 assigned grasp files containing 1,359,944 grasp records. The final import loaded 1,357,702 new grasps and skipped 2,242 previously imported grasps to prevent duplicates.
- Data validation: Implemented checks for finite configuration values, quaternion normalization, squeeze configuration consistency, robotic hand joint limits, and source scene path consistency. The final import identified 3,549 additional joint-limit failures; these grasps were retained and the failures recorded rather than removing the records.
- Database integrity: Developed SQL validation queries to check table counts, duplicate records, configuration dimensions, primary and foreign key references, metric values, physical properties, split assignments, and source file checksums.
- SQL research queries: Implemented the required Queries A–H and eight additional research queries (I–P).
- Database views: Created v_grasp_details and v_validity_summary to simplify access to grasp information and validity outcomes.

## Research Background Summary



## Source Inventory

## ER Diagram

A pdf of out ER diagram can be found in the docs folder. It is labeled as `ER_Diagram.pdf`. 
This ER diagram has 

## Relational Design

## Specific 3NF Examples

## ETL Approach

exporting and importing testing validation files - validation

## Actual SQL Findings

tbd

## Quality Issues

null values
one of the files was reading through the hands and some got voided since they didnt have data (2000-3000), still works but when you process the data 

## Limitions

ram and memory

## Conclusion

summary 
