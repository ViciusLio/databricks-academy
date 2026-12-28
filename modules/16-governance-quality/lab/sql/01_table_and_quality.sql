-- Step 1: a synthetic table with comments and enforced constraints. Replace <catalog>. Run in the SQL editor (a SQL warehouse).
-- Syntax: constraints, comments pages (see ../../sources.yml). NOT executed by the author.
-- Schema name below is the dev default (gov_lab_dev); change it if you changed the bundle variable.

CREATE OR REPLACE TABLE <catalog>.gov_lab_dev.customers (
  customer_id INT NOT NULL,
  country     STRING,
  email       STRING
) COMMENT 'Synthetic customers for the governance lab';

INSERT INTO <catalog>.gov_lab_dev.customers VALUES
  (1, 'IT', 'anna@example.test'),
  (2, 'DE', 'bruno@example.test'),
  (3, 'IT', 'carla@example.test');

-- NOT NULL and CHECK are enforced by Delta (a violation fails the write). PRIMARY KEY, FOREIGN KEY, UNIQUE are informational only.
ALTER TABLE <catalog>.gov_lab_dev.customers ADD CONSTRAINT valid_country CHECK (country IN ('IT', 'DE', 'FR'));

-- This write must FAIL (expected: a constraint violation error). That failure is the result.
INSERT INTO <catalog>.gov_lab_dev.customers VALUES (4, 'XX', 'dino@example.test');

-- Column comment (comments page): owner, or MODIFY and SELECT plus USE CATALOG and USE SCHEMA.
ALTER TABLE <catalog>.gov_lab_dev.customers ALTER COLUMN email COMMENT 'Customer email (synthetic, personal data)';
