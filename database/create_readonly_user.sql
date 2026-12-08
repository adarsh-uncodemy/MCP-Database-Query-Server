-- Run as a MySQL admin. Replace the password, and use the same value in .env.
CREATE USER IF NOT EXISTS 'mcp_readonly'@'localhost' IDENTIFIED BY 'change_me';
GRANT SELECT ON company_analytics.* TO 'mcp_readonly'@'localhost';
FLUSH PRIVILEGES;
