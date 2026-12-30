-- The temporary tables belong to one run. Duplicate keys stop the load.
CREATE TEMP TABLE orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    status text NOT NULL,
    purchased timestamp NOT NULL,
    delivered timestamp,
    promised timestamp
) ON COMMIT DROP;

CREATE TEMP TABLE items (
    order_id integer REFERENCES orders,
    item_no integer,
    price integer NOT NULL CHECK (price >= 0),
    freight integer NOT NULL CHECK (freight >= 0),
    PRIMARY KEY (order_id, item_no)
) ON COMMIT DROP;

CREATE TEMP TABLE payments (
    order_id integer REFERENCES orders,
    payment_no integer,
    amount integer NOT NULL CHECK (amount >= 0),
    PRIMARY KEY (order_id, payment_no)
) ON COMMIT DROP;
