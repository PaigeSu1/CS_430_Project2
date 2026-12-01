
-- CS430 Final Project - Team 3
-- Foreign Key and Orphan Validation

USE cs430_team3;

-- Verify foreign key enforcement
SELECT
    @@SESSION.foreign_key_checks AS foreign_key_checks;

-- List all foreign key relationships
SELECT
    TABLE_NAME AS child_table,
    COLUMN_NAME AS foreign_key_column,
    REFERENCED_TABLE_NAME AS parent_table,
    REFERENCED_COLUMN_NAME AS parent_column
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'cs430_team3'
AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;

-- Count foreign key constraints
SELECT COUNT(*) AS total_foreign_keys
FROM information_schema.REFERENTIAL_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = 'cs430_team3';

-- Generate orphan checks for every foreign key
SELECT CONCAT(
    'SELECT ',
    QUOTE(CONCAT(TABLE_NAME, '.', COLUMN_NAME)),
    ' AS relationship, COUNT(*) AS orphan_count ',
    'FROM `', TABLE_NAME, '` c ',
    'LEFT JOIN `', REFERENCED_TABLE_NAME, '` p ',
    'ON c.`', COLUMN_NAME, '` = p.`',
    REFERENCED_COLUMN_NAME, '` ',
    'WHERE c.`', COLUMN_NAME, '` IS NOT NULL ',
    'AND p.`', REFERENCED_COLUMN_NAME, '` IS NULL;'
) AS orphan_check_sql
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'cs430_team3'
AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;
