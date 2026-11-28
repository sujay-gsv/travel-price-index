-- Basket seed data. Weights are hackathon placeholders (see docs/ARCHITECTURE.md).

INSERT INTO modes (code, name, weight) VALUES
    ('flight', 'Flight', 0.30),
    ('train',  'Train',  0.50),
    ('bus',    'Bus',    0.20)
ON CONFLICT (code) DO NOTHING;

INSERT INTO cities (code, name, state) VALUES
    ('DEL', 'New Delhi',   'Delhi'),
    ('BOM', 'Mumbai',      'Maharashtra'),
    ('JAI', 'Jaipur',      'Rajasthan'),
    ('GOI', 'Goa',         'Goa'),
    ('BLR', 'Bengaluru',   'Karnataka'),
    ('MAA', 'Chennai',     'Tamil Nadu'),
    ('HYD', 'Hyderabad',   'Telangana'),
    ('LKO', 'Lucknow',     'Uttar Pradesh'),
    ('AMD', 'Ahmedabad',   'Gujarat'),
    ('CCU', 'Kolkata',     'West Bengal'),
    ('BBI', 'Bhubaneswar', 'Odisha')
ON CONFLICT (code) DO NOTHING;

-- Every city pair is in the basket once per mode.
INSERT INTO routes (origin_id, dest_id, mode_id, distance_km, weight)
SELECT o.id, d.id, m.id, p.distance_km, p.weight
FROM (VALUES
    ('DEL', 'BOM', 1400, 3.0),
    ('DEL', 'JAI',  280, 1.5),
    ('BOM', 'GOI',  590, 1.5),
    ('BLR', 'MAA',  350, 2.0),
    ('HYD', 'BLR',  570, 2.0),
    ('DEL', 'LKO',  510, 1.5),
    ('BOM', 'AMD',  525, 1.5),
    ('CCU', 'BBI',  440, 1.0)
) AS p (origin, dest, distance_km, weight)
JOIN cities o ON o.code = p.origin
JOIN cities d ON d.code = p.dest
CROSS JOIN modes m
ON CONFLICT (origin_id, dest_id, mode_id) DO NOTHING;

INSERT INTO sources (name, mode_id, kind, is_sample, url)
SELECT s.name, m.id, s.kind, s.is_sample, s.url
FROM (VALUES
    ('ixigo-cheap-flights', 'flight', 'scrape', FALSE, 'https://www.ixigo.com/cheap-flights/'),
    ('sample-train',        'train',  'sample', TRUE,  NULL),
    ('sample-bus',          'bus',    'sample', TRUE,  NULL)
) AS s (name, mode, kind, is_sample, url)
JOIN modes m ON m.code = s.mode
ON CONFLICT (name) DO NOTHING;
