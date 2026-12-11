-- Fictional data only
INSERT INTO customers (full_name, email) VALUES
 ('Bukhosi Example','bukhosi@example.com'),
 ('Brian Sample','brian@example.com'),
 ('Jay Demo','jay@example.com'),
 ('Nyasha Test','nyasha@example.com');   -- never sends a transfer

INSERT INTO recipients (customer_id, full_name, phone) VALUES
 (1,'Mercy Example','+26390375611'),
 (1,'Jane Example','+26327354682'),
 (2,'Linda Sample','+26398347553'),
 (3,'Mike Demo','+26398479844'),
 (3,'John Demo','+2630874975');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
 (1,1,100.00, 3.00, 103.00,'PENDING',   now() - interval '10 minutes'),
 (1,2, 50.00, 2.00,  52.00,'PENDING',   now() - interval '3 hours'),
 (2,3,500.00,15.00, 515.00,'PENDING',   now() - interval '2 days'),
 (1,1,200.00, 6.00, 206.00,'PAID',      now() - interval '1 day'),
 (2,3, 10.00, 2.00,  12.00,'PAID',      now() - interval '4 days'),
 (3,4,1000.00,30.00,1030.00,'PAID',     now() - interval '5 days'),
 (3,5, 75.00, 2.25,  77.25,'FAILED',    now() - interval '6 days'),
 (1,2, 80.00, 2.40,  82.40,'CANCELLED', now() - interval '3 days'),
 (2,3,300.00, 9.00, 309.00,'PAID',      now() - interval '40 days'),
 (3,4,150.00, 4.50, 154.50,'PAID',      now() - interval '70 days');
