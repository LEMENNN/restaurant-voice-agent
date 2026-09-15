CREATE TABLE restaurants (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE tables (
    id INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL,
    capacity INTEGER NOT NULL,

    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(id)
);

CREATE TABLE reservations (
    id INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL,
    table_id INTEGER,
    customer_name TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    guests INTEGER NOT NULL,

    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(id),

    FOREIGN KEY (table_id)
        REFERENCES tables(id)
);