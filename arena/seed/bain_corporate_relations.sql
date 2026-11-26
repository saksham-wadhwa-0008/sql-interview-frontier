-- ====================================================================
-- BAIN & COMPANY: CORPORATE RELATIONS & CLIENT INTELLIGENCE SCHEMA
-- ====================================================================

DROP TABLE IF EXISTS commercial_opportunities;
DROP TABLE IF EXISTS partner_engagements;
DROP TABLE IF EXISTS strategic_partnerships;
DROP TABLE IF EXISTS bain_contacts;
DROP TABLE IF EXISTS bain_accounts;

CREATE TABLE bain_accounts (
    account_id INTEGER PRIMARY KEY,
    company_name TEXT NOT NULL,
    industry TEXT NOT NULL,
    tier TEXT NOT NULL, -- 'Tier 1 Priority', 'Tier 2 Strategic', 'Tier 3 Emerging'
    is_client INTEGER NOT NULL, -- 1 = Existing Client, 0 = Prospect
    relationship_partner TEXT NOT NULL
);

CREATE TABLE bain_contacts (
    contact_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    title TEXT NOT NULL,
    c_suite_flag INTEGER NOT NULL, -- 1 = CEO/CFO/COO, 0 = VP/Director
    email TEXT NOT NULL,
    FOREIGN KEY (account_id) REFERENCES bain_accounts(account_id)
);

CREATE TABLE strategic_partnerships (
    partnership_id INTEGER PRIMARY KEY,
    platform_name TEXT NOT NULL, -- 'World Economic Forum (WEF)', 'Wall Street Journal (WSJ)'
    annual_sponsorship_usd REAL NOT NULL,
    initiative_name TEXT NOT NULL
);

CREATE TABLE partner_engagements (
    engagement_id INTEGER PRIMARY KEY,
    partnership_id INTEGER NOT NULL,
    contact_id INTEGER NOT NULL,
    account_id INTEGER NOT NULL,
    engagement_date TEXT NOT NULL,
    engagement_type TEXT NOT NULL, -- 'Davos Roundtable', 'WSJ CEO Council', 'Private Bilateral', 'Digital Webinar'
    engagement_score INTEGER NOT NULL, -- 1 to 10
    FOREIGN KEY (partnership_id) REFERENCES strategic_partnerships(partnership_id),
    FOREIGN KEY (contact_id) REFERENCES bain_contacts(contact_id),
    FOREIGN KEY (account_id) REFERENCES bain_accounts(account_id)
);

CREATE TABLE commercial_opportunities (
    opp_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    opportunity_name TEXT NOT NULL,
    pipeline_stage TEXT NOT NULL, -- 'Closed Won', 'Closed Lost', 'Negotiation', 'Proposal'
    contract_value_usd REAL NOT NULL,
    close_date TEXT,
    created_date TEXT NOT NULL,
    FOREIGN KEY (account_id) REFERENCES bain_accounts(account_id)
);

-- ====================================================================
-- SEED DATA
-- ====================================================================

INSERT INTO bain_accounts VALUES
(101, 'Novartis Global', 'Healthcare / Pharma', 'Tier 1 Priority', 1, 'Manny Maceda'),
(102, 'Siemens Energy', 'Industrial / Energy', 'Tier 1 Priority', 1, 'Christophe De Vusser'),
(103, 'Tata Consultancy Services', 'Technology', 'Tier 2 Strategic', 0, 'Parijat Ghosh'),
(104, 'Allianz SE', 'Financial Services', 'Tier 1 Priority', 1, 'Francois Faelli'),
(105, 'Unilever PLC', 'Consumer Products', 'Tier 2 Strategic', 0, 'Sophie Miller'),
(106, 'HDFC Bank', 'Financial Services', 'Tier 3 Emerging', 0, 'Rohan Verma');

INSERT INTO bain_contacts VALUES
(1, 101, 'Dr. Vas Narasimhan', 'Chief Executive Officer', 1, 'vas.n@novartis.com'),
(2, 101, 'Karen Hale', 'Chief Legal Officer', 1, 'karen.h@novartis.com'),
(3, 102, 'Christian Bruch', 'President & CEO', 1, 'c.bruch@siemens-energy.com'),
(4, 103, 'K. Krithivasan', 'CEO & MD', 1, 'k.krit@tcs.com'),
(5, 104, 'Oliver Bate', 'Chairman of the Board of Management', 1, 'oliver.bate@allianz.com'),
(6, 105, 'Hein Schumacher', 'CEO', 1, 'hein.s@unilever.com'),
(7, 106, 'Sashidhar Jagdishan', 'MD & CEO', 1, 'sashi.j@hdfcbank.com');

INSERT INTO strategic_partnerships VALUES
(1, 'World Economic Forum (WEF)', 2500000.0, 'Davos Annual Meeting & Strategic Intelligence'),
(2, 'Wall Street Journal (WSJ)', 1200000.0, 'WSJ CEO Council & Global Executive Series');

INSERT INTO partner_engagements VALUES
(1, 1, 1, 101, '2026-01-20', 'Davos Roundtable', 10),
(2, 1, 2, 101, '2026-01-21', 'Private Bilateral', 8),
(3, 1, 3, 102, '2026-01-22', 'Davos Roundtable', 9),
(4, 2, 4, 103, '2026-03-10', 'WSJ CEO Council', 7),
(5, 1, 5, 104, '2026-01-20', 'Davos Roundtable', 9),
(6, 2, 6, 105, '2026-03-11', 'WSJ CEO Council', 8),
(7, 2, 7, 106, '2026-05-15', 'Digital Webinar', 5);

INSERT INTO commercial_opportunities VALUES
(1, 101, 'Novartis Commercial Transformation', 'Closed Won', 4500000.0, '2026-04-10', '2026-02-01'),
(2, 102, 'Siemens Energy Decarbonization Roadmap', 'Closed Won', 3800000.0, '2026-05-15', '2026-02-15'),
(3, 103, 'TCS AI Scale Enterprise Strategy', 'Negotiation', 2200000.0, NULL, '2026-03-25'),
(4, 104, 'Allianz Generative AI Claims Engine', 'Closed Won', 5100000.0, '2026-06-01', '2026-02-10'),
(5, 105, 'Unilever Direct-to-Consumer Restructuring', 'Proposal', 1800000.0, NULL, '2026-04-05'),
(6, 106, 'HDFC Digital Wealth Architecture', 'Closed Lost', 950000.0, '2026-06-20', '2026-05-20');
