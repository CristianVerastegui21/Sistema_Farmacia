-- Tabla de clientes
CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    telefono VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(100),
    direccion TEXT,
    email VARCHAR(100),
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    es_nuevo BOOLEAN DEFAULT TRUE
);

-- Tabla de medicamentos
CREATE TABLE medicamentos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    precio DECIMAL(10,2) NOT NULL,
    stock INTEGER NOT NULL,
    categoria VARCHAR(100),
    requiere_receta BOOLEAN DEFAULT FALSE,
    activo BOOLEAN DEFAULT TRUE
);

-- Tabla de pedidos
CREATE TABLE pedidos (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER REFERENCES clientes(id),
    fecha_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(50) DEFAULT 'pendiente',
    total DECIMAL(10,2),
    direccion_entrega TEXT,
    metodo_pago VARCHAR(50),
    id_transaccion_paypal VARCHAR(100),
    voucher_url TEXT
);

-- Tabla de items del pedido
CREATE TABLE pedido_items (
    id SERIAL PRIMARY KEY,
    pedido_id INTEGER REFERENCES pedidos(id),
    medicamento_id INTEGER REFERENCES medicamentos(id),
    cantidad INTEGER NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL
);

INSERT INTO medicamentos (nombre, descripcion, precio, stock, categoria, requiere_receta, activo)
VALUES 
('Paracetamol 500mg', 'Analgésico y antipirético', 5.50, 100, 'Analgésico', FALSE, TRUE),
('Ibuprofeno 400mg', 'Antiinflamatorio no esteroideo', 8.00, 120, 'Antiinflamatorio', FALSE, TRUE),
('Amoxicilina 500mg', 'Antibiótico de amplio espectro', 12.00, 80, 'Antibiótico', TRUE, TRUE);
