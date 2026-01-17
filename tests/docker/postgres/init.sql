-- Initialize database schema and seed data for Issue Tracker

-- Create issues table
CREATE TABLE IF NOT EXISTS issues (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    priority VARCHAR(50) NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
    status VARCHAR(50) NOT NULL CHECK (status IN ('open', 'in_progress', 'closed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster queries
CREATE INDEX idx_issues_status ON issues(status);
CREATE INDEX idx_issues_priority ON issues(priority);
CREATE INDEX idx_issues_created_at ON issues(created_at DESC);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to auto-update updated_at
CREATE TRIGGER update_issues_updated_at 
    BEFORE UPDATE ON issues
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Seed data with sample issues
INSERT INTO issues (id, title, description, priority, status) VALUES
    ('a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d', 'Setup CI/CD Pipeline', 'Configure GitHub Actions for automated testing and deployment', 'high', 'open'),
    ('b2c3d4e5-f6a7-4b5c-9d0e-1f2a3b4c5d6e', 'Add User Authentication', 'Implement JWT-based authentication system', 'high', 'in_progress'),
    ('c3d4e5f6-a7b8-4c5d-0e1f-2a3b4c5d6e7f', 'Improve API Documentation', 'Add more examples and descriptions to OpenAPI docs', 'medium', 'open'),
    ('d4e5f6a7-b8c9-4d5e-1f2a-3b4c5d6e7f8a', 'Fix Database Connection Pool', 'Optimize connection pooling for better performance', 'high', 'in_progress'),
    ('e5f6a7b8-c9d0-4e5f-2a3b-4c5d6e7f8a9b', 'Update Dependencies', 'Upgrade all packages to latest stable versions', 'low', 'open'),
    ('f6a7b8c9-d0e1-4f5a-3b4c-5d6e7f8a9b0c', 'Add Rate Limiting Tests', 'Write unit tests for rate limiting middleware', 'medium', 'closed'),
    ('a7b8c9d0-e1f2-4a5b-4c5d-6e7f8a9b0c1d', 'Implement Caching Layer', 'Add Redis caching for frequently accessed data', 'medium', 'open'),
    ('b8c9d0e1-f2a3-4b5c-5d6e-7f8a9b0c1d2e', 'Create Admin Dashboard', 'Build admin panel for issue management', 'low', 'open');

-- Display seeded data
SELECT 
    id,
    title,
    priority,
    status,
    created_at
FROM issues
ORDER BY created_at DESC;

-- Show table info
\d issues
