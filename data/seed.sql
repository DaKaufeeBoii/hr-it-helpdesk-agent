-- HR/IT Helpdesk PostgreSQL Seed Script (25 Employees, 25 Leave Records, 38 IT Assets, 8 Tickets)

CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(16) PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    department VARCHAR(64) NOT NULL,
    role VARCHAR(64) NOT NULL,
    manager_id VARCHAR(16),
    work_email VARCHAR(120) NOT NULL,
    personal_phone VARCHAR(32) NOT NULL,
    ssn_last4 VARCHAR(4) NOT NULL,
    salary_usd INTEGER NOT NULL,
    hire_date DATE NOT NULL,
    location VARCHAR(64) NOT NULL
);

CREATE TABLE IF NOT EXISTS leave_balances (
    employee_id VARCHAR(16) PRIMARY KEY REFERENCES employees(employee_id),
    annual_days_total INTEGER NOT NULL DEFAULT 20,
    annual_days_used INTEGER NOT NULL DEFAULT 0,
    annual_days_left INTEGER NOT NULL DEFAULT 20,
    sick_days_left INTEGER NOT NULL DEFAULT 10,
    parental_days_left INTEGER NOT NULL DEFAULT 0,
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS it_assets (
    asset_id VARCHAR(16) PRIMARY KEY,
    employee_id VARCHAR(16) REFERENCES employees(employee_id),
    device_type VARCHAR(64) NOT NULL,
    model VARCHAR(100) NOT NULL,
    serial_number VARCHAR(64) NOT NULL,
    assigned_date DATE NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id SERIAL PRIMARY KEY,
    employee_id VARCHAR(16) NOT NULL,
    category VARCHAR(32) NOT NULL,
    summary TEXT NOT NULL,
    priority VARCHAR(16) NOT NULL DEFAULT 'medium',
    status VARCHAR(32) NOT NULL DEFAULT 'open',
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

INSERT INTO employees (employee_id, full_name, department, role, manager_id, work_email, personal_phone, ssn_last4, salary_usd, hire_date, location) VALUES
('E101', 'Alice Johnson', 'Engineering', 'Staff Software Engineer', 'E100', 'alice.johnson@company.internal', '+1-415-555-0101', '4821', 185000, '2022-03-15', 'San Francisco'),
('E102', 'Bob Martinez', 'Engineering', 'Backend Engineer', 'E101', 'bob.martinez@company.internal', '+1-415-555-0102', '9134', 142000, '2023-06-01', 'Austin'),
('E103', 'Carol Chen', 'Product', 'Senior Product Manager', 'E100', 'carol.chen@company.internal', '+1-212-555-0103', '7742', 165000, '2021-11-10', 'New York'),
('E104', 'David Kim', 'People Ops', 'HR Specialist', 'E105', 'david.kim@company.internal', '+1-312-555-0104', '3390', 98000, '2024-01-08', 'Chicago'),
('E105', 'Elena Rostova', 'IT', 'IT Operations Lead', 'E100', 'elena.rostova@company.internal', '+1-206-555-0105', '6055', 155000, '2020-09-20', 'Seattle'),
('E106', 'Marcus Vance', 'Engineering', 'Platform Engineer', 'E101', 'marcus.vance@company.internal', '+1-415-555-0106', '2218', 158000, '2022-08-14', 'San Francisco'),
('E107', 'Priya Nair', 'Engineering', 'ML Systems Engineer', 'E101', 'priya.nair@company.internal', '+1-206-555-0107', '8492', 172000, '2023-01-19', 'Seattle'),
('E108', 'Lucas Weber', 'Engineering', 'Frontend Engineer', 'E101', 'lucas.weber@company.internal', '+1-512-555-0108', '5531', 136000, '2024-02-05', 'Austin'),
('E109', 'Sophia Alvarez', 'Engineering', 'Security Engineer', 'E105', 'sophia.alvarez@company.internal', '+1-212-555-0109', '7104', 168000, '2021-05-11', 'New York'),
('E110', 'Ethan Brooks', 'Engineering', 'Site Reliability Engineer', 'E101', 'ethan.brooks@company.internal', '+1-303-555-0110', '3947', 151000, '2022-10-03', 'Denver'),
('E111', 'Hannah Abbott', 'Product', 'Product Operations Manager', 'E103', 'hannah.abbott@company.internal', '+1-617-555-0111', '1285', 134000, '2023-03-27', 'Boston'),
('E112', 'Noah Takahashi', 'Product', 'Technical Product Manager', 'E103', 'noah.takahashi@company.internal', '+1-415-555-0112', '6670', 149000, '2022-06-18', 'San Francisco'),
('E113', 'Maya Lin', 'Product', 'Associate Product Manager', 'E103', 'maya.lin@company.internal', '+1-212-555-0113', '9043', 118000, '2024-04-15', 'New York'),
('E114', 'Olivia Bennett', 'People Ops', 'VP of People', 'E100', 'olivia.bennett@company.internal', '+1-312-555-0114', '4419', 195000, '2020-02-10', 'Chicago'),
('E115', 'Liam OConnor', 'People Ops', 'Technical Recruiter', 'E114', 'liam.oconnor@company.internal', '+1-617-555-0115', '5820', 112000, '2023-07-12', 'Boston'),
('E116', 'Amara Okafor', 'People Ops', 'Benefits & Compensation Lead', 'E114', 'amara.okafor@company.internal', '+1-312-555-0116', '3091', 129000, '2021-09-01', 'Chicago'),
('E117', 'Caleb Wright', 'IT', 'Senior Systems Administrator', 'E105', 'caleb.wright@company.internal', '+1-206-555-0117', '7364', 138000, '2021-12-06', 'Seattle'),
('E118', 'Zoe Patel', 'IT', 'IT Support Specialist', 'E105', 'zoe.patel@company.internal', '+1-512-555-0118', '1952', 94000, '2024-05-01', 'Austin'),
('E119', 'Daniel Park', 'IT', 'Endpoint Security Engineer', 'E105', 'daniel.park@company.internal', '+1-415-555-0119', '8816', 146000, '2022-11-14', 'San Francisco'),
('E120', 'Rachel Green', 'Finance', 'Corporate Controller', 'E100', 'rachel.green@company.internal', '+1-212-555-0120', '4702', 176000, '2021-04-05', 'New York'),
('E121', 'Victor Hugo', 'Finance', 'Senior Financial Analyst', 'E120', 'victor.hugo@company.internal', '+1-312-555-0121', '6239', 124000, '2023-02-20', 'Chicago'),
('E122', 'Nadia Mansour', 'Finance', 'Payroll & Compliance Specialist', 'E120', 'nadia.mansour@company.internal', '+1-617-555-0122', '9510', 108000, '2022-07-25', 'Boston'),
('E123', 'Julian Scott', 'Design', 'Staff Product Designer', 'E103', 'julian.scott@company.internal', '+1-415-555-0123', '2648', 162000, '2021-08-09', 'San Francisco'),
('E124', 'Chloe Moreau', 'Design', 'Design Systems Lead', 'E123', 'chloe.moreau@company.internal', '+1-212-555-0124', '5193', 148000, '2022-12-01', 'New York'),
('E125', 'Samir Hassan', 'Design', 'UX Researcher', 'E123', 'samir.hassan@company.internal', '+1-303-555-0125', '8074', 131000, '2023-09-18', 'Denver')
ON CONFLICT (employee_id) DO NOTHING;

INSERT INTO leave_balances (employee_id, annual_days_total, annual_days_used, annual_days_left, sick_days_left, parental_days_left) VALUES
('E101', 20, 6, 14, 9, 0),
('E102', 20, 8, 12, 7, 0),
('E103', 20, 15, 5, 10, 0),
('E104', 20, 2, 18, 10, 0),
('E105', 20, 10, 10, 8, 0),
('E106', 20, 4, 16, 10, 0),
('E107', 20, 9, 11, 6, 60),
('E108', 20, 1, 19, 9, 0),
('E109', 20, 12, 8, 10, 0),
('E110', 20, 7, 13, 8, 0),
('E111', 20, 11, 9, 7, 0),
('E112', 20, 5, 15, 10, 0),
('E113', 20, 3, 17, 9, 0),
('E114', 25, 10, 15, 10, 0),
('E115', 20, 6, 14, 8, 0),
('E116', 20, 14, 6, 10, 45),
('E117', 20, 8, 12, 9, 0),
('E118', 20, 0, 20, 10, 0),
('E119', 20, 13, 7, 5, 0),
('E120', 22, 9, 13, 10, 0),
('E121', 20, 4, 16, 8, 0),
('E122', 20, 7, 13, 9, 0),
('E123', 20, 16, 4, 10, 0),
('E124', 20, 5, 15, 7, 0),
('E125', 20, 2, 18, 10, 0)
ON CONFLICT (employee_id) DO NOTHING;

INSERT INTO it_assets (asset_id, employee_id, device_type, model, serial_number, assigned_date, status) VALUES
('AST-001', 'E101', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X101MBP', '2024-02-01', 'active'),
('AST-002', 'E102', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X102MBP', '2023-06-05', 'active'),
('AST-003', 'E102', 'Security Key', 'YubiKey 5C NFC', 'YK-992817', '2023-06-05', 'active'),
('AST-004', 'E103', 'Laptop', 'MacBook Air 13 M3', 'C02X103MBA', '2024-01-15', 'active'),
('AST-005', 'E104', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448210', '2024-01-10', 'active'),
('AST-006', 'E105', 'Laptop', 'MacBook Pro 16 M3 Max', 'C02X105MBP', '2023-11-20', 'active'),
('AST-007', 'E101', 'Monitor', 'Dell UltraSharp 27 4K U2723QE', 'DL-2723-101', '2024-02-01', 'active'),
('AST-008', 'E101', 'Security Key', 'YubiKey 5C NFC', 'YK-992801', '2022-03-16', 'active'),
('AST-009', 'E103', 'Phone', 'iPhone 15 Pro Corporate', 'IMEI-358103', '2024-01-15', 'active'),
('AST-010', 'E105', 'Security Key', 'YubiKey 5C NFC', 'YK-992805', '2020-09-21', 'active'),
('AST-011', 'E105', 'Monitor', 'Dell UltraSharp 27 4K U2723QE', 'DL-2723-105', '2023-11-20', 'active'),
('AST-012', 'E106', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X106MBP', '2022-08-15', 'active'),
('AST-013', 'E106', 'Security Key', 'YubiKey 5C NFC', 'YK-992806', '2022-08-15', 'active'),
('AST-014', 'E107', 'Laptop', 'MacBook Pro 16 M3 Max', 'C02X107MBP', '2023-01-20', 'active'),
('AST-015', 'E107', 'Monitor', 'Dell UltraSharp 27 4K U2723QE', 'DL-2723-107', '2023-01-20', 'active'),
('AST-016', 'E108', 'Laptop', 'MacBook Air 15 M3', 'C02X108MBA', '2024-02-06', 'active'),
('AST-017', 'E109', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448209', '2023-09-12', 'active'),
('AST-018', 'E109', 'Security Key', 'YubiKey 5C NFC', 'YK-992809', '2021-05-12', 'active'),
('AST-019', 'E110', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X110MBP', '2022-10-04', 'active'),
('AST-020', 'E110', 'Phone', 'iPhone 15 Pro Corporate', 'IMEI-358110', '2023-10-01', 'active'),
('AST-021', 'E111', 'Laptop', 'MacBook Air 13 M3', 'C02X111MBA', '2023-03-28', 'active'),
('AST-022', 'E112', 'Laptop', 'MacBook Pro 14 M3', 'C02X112MBP', '2022-06-20', 'active'),
('AST-023', 'E113', 'Laptop', 'MacBook Air 13 M3', 'C02X113MBA', '2024-04-16', 'active'),
('AST-024', 'E114', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X114MBP', '2023-11-01', 'active'),
('AST-025', 'E114', 'Phone', 'iPhone 15 Pro Corporate', 'IMEI-358114', '2023-11-01', 'active'),
('AST-026', 'E115', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448215', '2023-07-13', 'active'),
('AST-027', 'E116', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448216', '2022-09-01', 'active'),
('AST-028', 'E117', 'Laptop', 'MacBook Pro 16 M3 Pro', 'C02X117MBP', '2022-12-01', 'active'),
('AST-029', 'E117', 'Security Key', 'YubiKey 5C NFC', 'YK-992817B', '2021-12-07', 'active'),
('AST-030', 'E118', 'Laptop', 'ThinkPad X1 Carbon Gen 12', 'PF-448218', '2024-05-02', 'active'),
('AST-031', 'E119', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X119MBP', '2022-11-15', 'active'),
('AST-032', 'E119', 'Security Key', 'YubiKey 5C NFC', 'YK-992819', '2022-11-15', 'active'),
('AST-033', 'E120', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448220', '2023-04-05', 'active'),
('AST-034', 'E121', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448221', '2023-02-21', 'active'),
('AST-035', 'E122', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448222', '2022-07-26', 'active'),
('AST-036', 'E123', 'Laptop', 'MacBook Pro 16 M3 Max', 'C02X123MBP', '2023-08-10', 'active'),
('AST-037', 'E123', 'Monitor', 'Dell UltraSharp 27 4K U2723QE', 'DL-2723-123', '2023-08-10', 'active'),
('AST-038', 'E124', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X124MBP', '2022-12-02', 'active'),
('AST-039', 'E125', 'Laptop', 'MacBook Air 15 M3', 'C02X125MBA', '2023-09-19', 'active')
ON CONFLICT (asset_id) DO NOTHING;

INSERT INTO tickets (ticket_id, employee_id, category, summary, priority, status, created_at) VALUES
(1, 'E102', 'it', 'WireGuard VPN certificate expiring in 3 days on macOS Sonoma', 'high', 'open', NOW() - INTERVAL '2 days'),
(2, 'E108', 'it', 'Request Figma & Linear SSO provisioning via Okta App Catalog', 'medium', 'in_progress', NOW() - INTERVAL '1 day'),
(3, 'E116', 'hr', 'Parental leave transition schedule confirmation for Q1', 'medium', 'open', NOW() - INTERVAL '3 days'),
(4, 'E111', 'it', 'Dell UltraSharp monitor USB-C power delivery intermittent', 'low', 'open', NOW() - INTERVAL '4 days'),
(5, 'E109', 'it', 'Provision spare YubiKey 5C NFC hardware token for Austin travel', 'high', 'resolved', NOW() - INTERVAL '7 days'),
(6, 'E121', 'hr', 'Home office ergonomic chair reimbursement receipt verification', 'low', 'resolved', NOW() - INTERVAL '6 days'),
(7, 'E119', 'it', 'Rotate CrowdStrike sensor token on Linux build runner', 'high', 'in_progress', NOW() - INTERVAL '12 hours'),
(8, 'E124', 'hr', 'Update Q1 PTO carryover approval for Design Systems team', 'medium', 'open', NOW() - INTERVAL '5 hours')
ON CONFLICT (ticket_id) DO NOTHING;

SELECT setval(pg_get_serial_sequence('tickets', 'ticket_id'), COALESCE((SELECT MAX(ticket_id) FROM tickets), 1));
