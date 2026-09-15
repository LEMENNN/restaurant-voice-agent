INSERT INTO restaurants (id, name)
VALUES (1, 'Mon Restaurant');


INSERT INTO tables (id, restaurant_id, capacity)
VALUES
    (1, 1, 2),
    (2, 1, 2),
    (3, 1, 4),
    (4, 1, 4),
    (5, 1, 6),
    (6, 1, 8);


INSERT INTO reservations (
    restaurant_id,
    table_id,
    customer_name,
    date,
    time,
    guests
)
VALUES
    (1, 3, 'Alice', '2026-12-25', '19:00', 4),
    (1, 1, 'Bob','2026-12-25', '19:00', 2),
    (1, 5, 'Charlie', '2026-12-25', '20:00', 6);