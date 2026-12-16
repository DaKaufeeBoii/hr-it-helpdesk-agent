-- HR/IT Helpdesk PostgreSQL Seed Script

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
('E105', 'Elena Rostova', 'IT', 'IT Operations Lead', 'E100', 'elena.rostova@company.internal', '+1-206-555-0105', '6055', 155000, '2020-09-20', 'Seattle')
ON CONFLICT (employee_id) DO NOTHING;

INSERT INTO leave_balances (employee_id, annual_days_total, annual_days_used, annual_days_left, sick_days_left, parental_days_left) VALUES
('E101', 20, 6, 14, 9, 0),
('E102', 20, 8, 12, 7, 0),
('E103', 20, 15, 5, 10, 0),
('E104', 20, 2, 18, 10, 0),
('E105', 20, 10, 10, 8, 0)
ON CONFLICT (employee_id) DO NOTHING;

INSERT INTO it_assets (asset_id, employee_id, device_type, model, serial_number, assigned_date, status) VALUES
('AST-001', 'E101', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X101MBP', '2024-02-01', 'active'),
('AST-002', 'E102', 'Laptop', 'MacBook Pro 14 M3 Pro', 'C02X102MBP', '2023-06-05', 'active'),
('AST-003', 'E102', 'Security Key', 'YubiKey 5C NFC', 'YK-992817', '2023-06-05', 'active'),
('AST-004', 'E103', 'Laptop', 'MacBook Air 13 M3', 'C02X103MBA', '2024-01-15', 'active'),
('AST-005', 'E104', 'Laptop', 'ThinkPad X1 Carbon Gen 11', 'PF-448210', '2024-01-10', 'active'),
('AST-006', 'E105', 'Laptop', 'MacBook Pro 16 M3 Max', 'C02X105MBP', '2023-11-20', 'active')
ON CONFLICT (asset_id) DO NOTHING;
