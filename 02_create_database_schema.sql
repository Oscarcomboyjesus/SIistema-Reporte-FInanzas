-- Script de creación del esquema de base de datos para el proyecto BI
-- Sistema de Gestión Financiera Inteligente

USE financial_bi;

-- Crear esquemas
CREATE SCHEMA IF NOT EXISTS dw_financial;
CREATE SCHEMA IF NOT EXISTS dm_gastos;
CREATE SCHEMA IF NOT EXISTS dm_deudas;
CREATE SCHEMA IF NOT EXISTS dm_inversiones;
CREATE SCHEMA IF NOT EXISTS dm_flujo;

-- =============================================
-- TABLAS DE HECHOS
-- =============================================

-- Tabla de hechos principal: TRANSACCIONES
CREATE TABLE dw_financial.fact_transacciones (
    id_transaccion INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_categoria INT NOT NULL,
    id_tiempo INT NOT NULL,
    monto DECIMAL(15,2) NOT NULL,
    tipo_transaccion ENUM('gasto', 'ingreso', 'transferencia') NOT NULL,
    descripcion TEXT,
    clasificacion_ia VARCHAR(100),
    nivel_riesgo INT DEFAULT 1,
    prediccion_deuda DECIMAL(5,2) DEFAULT 0.00,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_usuario (id_usuario),
    INDEX idx_categoria (id_categoria),
    INDEX idx_tiempo (id_tiempo),
    INDEX idx_fecha (fecha_creacion)
);

-- Tabla de hechos: DEUDAS
CREATE TABLE dw_financial.fact_deudas (
    id_deuda INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_tipo_deuda INT NOT NULL,
    id_tiempo INT NOT NULL,
    monto_original DECIMAL(15,2) NOT NULL,
    saldo_actual DECIMAL(15,2) NOT NULL,
    interes DECIMAL(5,2) NOT NULL,
    fecha_vencimiento DATE NOT NULL,
    probabilidad_default DECIMAL(5,2) DEFAULT 0.00,
    score_credito INT DEFAULT 0,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_usuario (id_usuario),
    INDEX idx_tipo (id_tipo_deuda),
    INDEX idx_tiempo (id_tiempo)
);

-- Tabla de hechos: INVERSIONES
CREATE TABLE dw_financial.fact_inversiones (
    id_inversion INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_tipo_inversion INT NOT NULL,
    id_tiempo INT NOT NULL,
    monto_invertido DECIMAL(15,2) NOT NULL,
    rendimiento_esperado DECIMAL(5,2) NOT NULL,
    riesgo INT NOT NULL,
    recomendacion_ia VARCHAR(100),
    score_recomendacion INT DEFAULT 0,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_usuario (id_usuario),
    INDEX idx_tipo (id_tipo_inversion),
    INDEX idx_tiempo (id_tiempo)
);

-- =============================================
-- TABLAS DE DIMENSIONES
-- =============================================

-- Dimensión: USUARIO
CREATE TABLE dw_financial.dim_usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    edad INT NOT NULL,
    ingresos_mensuales DECIMAL(15,2) NOT NULL,
    perfil_riesgo ENUM('conservador', 'moderado', 'agresivo') DEFAULT 'moderado',
    capacidad_ahorro DECIMAL(15,2) DEFAULT 0.00,
    objetivos_financieros TEXT,
    score_credito INT DEFAULT 0,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    INDEX idx_email (email),
    INDEX idx_perfil (perfil_riesgo)
);

-- Dimensión: TIEMPO
CREATE TABLE dw_financial.dim_tiempo (
    id_tiempo INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    año INT NOT NULL,
    mes INT NOT NULL,
    trimestre INT NOT NULL,
    dia_semana INT NOT NULL,
    nombre_dia VARCHAR(10) NOT NULL,
    es_fin_mes BOOLEAN DEFAULT FALSE,
    es_fin_ano BOOLEAN DEFAULT FALSE,
    periodo_fiscal VARCHAR(10),
    estacion VARCHAR(10),
    UNIQUE KEY unique_fecha (fecha),
    INDEX idx_año (año),
    INDEX idx_mes (mes),
    INDEX idx_trimestre (trimestre)
);

-- Dimensión: CATEGORÍA
CREATE TABLE dw_financial.dim_categoria (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre_categoria VARCHAR(100) NOT NULL,
    tipo_esencial ENUM('esencial', 'no_esencial', 'opcional') DEFAULT 'no_esencial',
    nivel_prioridad INT DEFAULT 1,
    patron_estacional VARCHAR(50),
    clasificacion_ia VARCHAR(100),
    nivel_riesgo INT DEFAULT 1,
    activo BOOLEAN DEFAULT TRUE,
    INDEX idx_tipo (tipo_esencial),
    INDEX idx_prioridad (nivel_prioridad)
);

-- Dimensión: TIPO DE DEUDA
CREATE TABLE dw_financial.dim_tipo_deuda (
    id_tipo_deuda INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    tasa_interes DECIMAL(5,2) NOT NULL,
    plazo_meses INT NOT NULL,
    nivel_riesgo ENUM('bajo', 'medio', 'alto') DEFAULT 'medio',
    garantia_requerida BOOLEAN DEFAULT FALSE,
    activo BOOLEAN DEFAULT TRUE
);

-- Dimensión: TIPO DE INVERSIÓN
CREATE TABLE dw_financial.dim_tipo_inversion (
    id_tipo_inversion INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    rendimiento_esperado DECIMAL(5,2) NOT NULL,
    nivel_riesgo ENUM('bajo', 'medio', 'alto') DEFAULT 'medio',
    plazo_minimo_meses INT DEFAULT 1,
    monto_minimo DECIMAL(15,2) DEFAULT 0.00,
    activo BOOLEAN DEFAULT TRUE
);

-- =============================================
-- DATOS DE MUESTRA
-- =============================================

-- Insertar categorías de gastos
INSERT INTO dw_financial.dim_categoria (nombre_categoria, tipo_esencial, nivel_prioridad, patron_estacional) VALUES
('Alimentación', 'esencial', 1, 'constante'),
('Transporte', 'esencial', 1, 'constante'),
('Vivienda', 'esencial', 1, 'constante'),
('Salud', 'esencial', 1, 'constante'),
('Educación', 'esencial', 2, 'escolar'),
('Entretenimiento', 'no_esencial', 3, 'vacacional'),
('Ropa', 'no_esencial', 3, 'estacional'),
('Tecnología', 'opcional', 4, 'promocional'),
('Viajes', 'opcional', 4, 'vacacional'),
('Ahorro', 'esencial', 1, 'constante');

-- Insertar tipos de deuda
INSERT INTO dw_financial.dim_tipo_deuda (nombre, descripcion, tasa_interes, plazo_meses, nivel_riesgo, garantia_requerida) VALUES
('Tarjeta de Crédito', 'Línea de crédito rotativa', 24.50, 12, 'alto', FALSE),
('Préstamo Personal', 'Préstamo sin garantía específica', 18.00, 24, 'medio', FALSE),
('Préstamo Hipotecario', 'Préstamo para vivienda', 8.50, 240, 'bajo', TRUE),
('Préstamo Automotriz', 'Préstamo para vehículo', 12.00, 60, 'medio', TRUE),
('Crédito Educativo', 'Préstamo para educación', 6.50, 120, 'bajo', FALSE);

-- Insertar tipos de inversión
INSERT INTO dw_financial.dim_tipo_inversion (nombre, descripcion, rendimiento_esperado, nivel_riesgo, plazo_minimo_meses, monto_minimo) VALUES
('Cuenta de Ahorro', 'Ahorro tradicional con bajo riesgo', 3.50, 'bajo', 1, 1000.00),
('Fondos de Inversión', 'Fondos diversificados', 8.00, 'medio', 12, 5000.00),
('Acciones', 'Inversión en bolsa de valores', 12.00, 'alto', 24, 10000.00),
('Bonos', 'Títulos de deuda gubernamental', 5.50, 'bajo', 6, 2000.00),
('Criptomonedas', 'Inversión en criptoactivos', 20.00, 'alto', 36, 1000.00);

-- Insertar usuarios de muestra
INSERT INTO dw_financial.dim_usuario (nombre, apellido, email, edad, ingresos_mensuales, perfil_riesgo, capacidad_ahorro, objetivos_financieros, score_credito) VALUES
('Juan', 'Pérez', 'juan.perez@email.com', 28, 15000.00, 'moderado', 3000.00, 'Comprar casa en 5 años', 750),
('María', 'González', 'maria.gonzalez@email.com', 35, 25000.00, 'conservador', 5000.00, 'Jubilación temprana', 820),
('Carlos', 'López', 'carlos.lopez@email.com', 42, 18000.00, 'agresivo', 2000.00, 'Inversión en negocios', 680),
('Ana', 'Martínez', 'ana.martinez@email.com', 30, 12000.00, 'conservador', 2000.00, 'Fondo de emergencia', 720),
('Luis', 'Rodríguez', 'luis.rodriguez@email.com', 26, 8000.00, 'moderado', 1000.00, 'Viajar por el mundo', 650);

-- Insertar fechas de muestra (últimos 12 meses)
INSERT INTO dw_financial.dim_tiempo (fecha, año, mes, trimestre, dia_semana, nombre_dia, es_fin_mes, es_fin_ano, periodo_fiscal, estacion)
SELECT 
    DATE_ADD('2023-01-01', INTERVAL seq.seq DAY) as fecha,
    YEAR(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) as año,
    MONTH(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) as mes,
    QUARTER(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) as trimestre,
    WEEKDAY(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) as dia_semana,
    DAYNAME(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) as nombre_dia,
    DAY(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) = DAY(LAST_DAY(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY))) as es_fin_mes,
    MONTH(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) = 12 AND DAY(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) = 31 as es_fin_ano,
    CONCAT('FY', YEAR(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY))) as periodo_fiscal,
    CASE 
        WHEN MONTH(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) IN (12,1,2) THEN 'Invierno'
        WHEN MONTH(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) IN (3,4,5) THEN 'Primavera'
        WHEN MONTH(DATE_ADD('2023-01-01', INTERVAL seq.seq DAY)) IN (6,7,8) THEN 'Verano'
        ELSE 'Otoño'
    END as estacion
FROM (
    SELECT 0 as seq UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION
    SELECT 10 UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15 UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION
    SELECT 20 UNION SELECT 21 UNION SELECT 22 UNION SELECT 23 UNION SELECT 24 UNION SELECT 25 UNION SELECT 26 UNION SELECT 27 UNION SELECT 28 UNION SELECT 29 UNION
    SELECT 30 UNION SELECT 31 UNION SELECT 32 UNION SELECT 33 UNION SELECT 34 UNION SELECT 35 UNION SELECT 36 UNION SELECT 37 UNION SELECT 38 UNION SELECT 39 UNION
    SELECT 40 UNION SELECT 41 UNION SELECT 42 UNION SELECT 43 UNION SELECT 44 UNION SELECT 45 UNION SELECT 46 UNION SELECT 47 UNION SELECT 48 UNION SELECT 49 UNION
    SELECT 50 UNION SELECT 51 UNION SELECT 52 UNION SELECT 53 UNION SELECT 54 UNION SELECT 55 UNION SELECT 56 UNION SELECT 57 UNION SELECT 58 UNION SELECT 59 UNION
    SELECT 60 UNION SELECT 61 UNION SELECT 62 UNION SELECT 63 UNION SELECT 64 UNION SELECT 65 UNION SELECT 66 UNION SELECT 67 UNION SELECT 68 UNION SELECT 69 UNION
    SELECT 70 UNION SELECT 71 UNION SELECT 72 UNION SELECT 73 UNION SELECT 74 UNION SELECT 75 UNION SELECT 76 UNION SELECT 77 UNION SELECT 78 UNION SELECT 79 UNION
    SELECT 80 UNION SELECT 81 UNION SELECT 82 UNION SELECT 83 UNION SELECT 84 UNION SELECT 85 UNION SELECT 86 UNION SELECT 87 UNION SELECT 88 UNION SELECT 89 UNION
    SELECT 90 UNION SELECT 91 UNION SELECT 92 UNION SELECT 93 UNION SELECT 94 UNION SELECT 95 UNION SELECT 96 UNION SELECT 97 UNION SELECT 98 UNION SELECT 99 UNION
    SELECT 100 UNION SELECT 101 UNION SELECT 102 UNION SELECT 103 UNION SELECT 104 UNION SELECT 105 UNION SELECT 106 UNION SELECT 107 UNION SELECT 108 UNION SELECT 109 UNION
    SELECT 110 UNION SELECT 111 UNION SELECT 112 UNION SELECT 113 UNION SELECT 114 UNION SELECT 115 UNION SELECT 116 UNION SELECT 117 UNION SELECT 118 UNION SELECT 119 UNION
    SELECT 120 UNION SELECT 121 UNION SELECT 122 UNION SELECT 123 UNION SELECT 124 UNION SELECT 125 UNION SELECT 126 UNION SELECT 127 UNION SELECT 128 UNION SELECT 129 UNION
    SELECT 130 UNION SELECT 131 UNION SELECT 132 UNION SELECT 133 UNION SELECT 134 UNION SELECT 135 UNION SELECT 136 UNION SELECT 137 UNION SELECT 138 UNION SELECT 139 UNION
    SELECT 140 UNION SELECT 141 UNION SELECT 142 UNION SELECT 143 UNION SELECT 144 UNION SELECT 145 UNION SELECT 146 UNION SELECT 147 UNION SELECT 148 UNION SELECT 149 UNION
    SELECT 150 UNION SELECT 151 UNION SELECT 152 UNION SELECT 153 UNION SELECT 154 UNION SELECT 155 UNION SELECT 156 UNION SELECT 157 UNION SELECT 158 UNION SELECT 159 UNION
    SELECT 160 UNION SELECT 161 UNION SELECT 162 UNION SELECT 163 UNION SELECT 164 UNION SELECT 165 UNION SELECT 166 UNION SELECT 167 UNION SELECT 168 UNION SELECT 169 UNION
    SELECT 170 UNION SELECT 171 UNION SELECT 172 UNION SELECT 173 UNION SELECT 174 UNION SELECT 175 UNION SELECT 176 UNION SELECT 177 UNION SELECT 178 UNION SELECT 179 UNION
    SELECT 180 UNION SELECT 181 UNION SELECT 182 UNION SELECT 183 UNION SELECT 184 UNION SELECT 185 UNION SELECT 186 UNION SELECT 187 UNION SELECT 188 UNION SELECT 189 UNION
    SELECT 190 UNION SELECT 191 UNION SELECT 192 UNION SELECT 193 UNION SELECT 194 UNION SELECT 195 UNION SELECT 196 UNION SELECT 197 UNION SELECT 198 UNION SELECT 199 UNION
    SELECT 200 UNION SELECT 201 UNION SELECT 202 UNION SELECT 203 UNION SELECT 204 UNION SELECT 205 UNION SELECT 206 UNION SELECT 207 UNION SELECT 208 UNION SELECT 209 UNION
    SELECT 210 UNION SELECT 211 UNION SELECT 212 UNION SELECT 213 UNION SELECT 214 UNION SELECT 215 UNION SELECT 216 UNION SELECT 217 UNION SELECT 218 UNION SELECT 219 UNION
    SELECT 220 UNION SELECT 221 UNION SELECT 222 UNION SELECT 223 UNION SELECT 224 UNION SELECT 225 UNION SELECT 226 UNION SELECT 227 UNION SELECT 228 UNION SELECT 229 UNION
    SELECT 230 UNION SELECT 231 UNION SELECT 232 UNION SELECT 233 UNION SELECT 234 UNION SELECT 235 UNION SELECT 236 UNION SELECT 237 UNION SELECT 238 UNION SELECT 239 UNION
    SELECT 240 UNION SELECT 241 UNION SELECT 242 UNION SELECT 243 UNION SELECT 244 UNION SELECT 245 UNION SELECT 246 UNION SELECT 247 UNION SELECT 248 UNION SELECT 249 UNION
    SELECT 250 UNION SELECT 251 UNION SELECT 252 UNION SELECT 253 UNION SELECT 254 UNION SELECT 255 UNION SELECT 256 UNION SELECT 257 UNION SELECT 258 UNION SELECT 259 UNION
    SELECT 260 UNION SELECT 261 UNION SELECT 262 UNION SELECT 263 UNION SELECT 264 UNION SELECT 265 UNION SELECT 266 UNION SELECT 267 UNION SELECT 268 UNION SELECT 269 UNION
    SELECT 270 UNION SELECT 271 UNION SELECT 272 UNION SELECT 273 UNION SELECT 274 UNION SELECT 275 UNION SELECT 276 UNION SELECT 277 UNION SELECT 278 UNION SELECT 279 UNION
    SELECT 280 UNION SELECT 281 UNION SELECT 282 UNION SELECT 283 UNION SELECT 284 UNION SELECT 285 UNION SELECT 286 UNION SELECT 287 UNION SELECT 288 UNION SELECT 289 UNION
    SELECT 290 UNION SELECT 291 UNION SELECT 292 UNION SELECT 293 UNION SELECT 294 UNION SELECT 295 UNION SELECT 296 UNION SELECT 297 UNION SELECT 298 UNION SELECT 299 UNION
    SELECT 300 UNION SELECT 301 UNION SELECT 302 UNION SELECT 303 UNION SELECT 304 UNION SELECT 305 UNION SELECT 306 UNION SELECT 307 UNION SELECT 308 UNION SELECT 309 UNION
    SELECT 310 UNION SELECT 311 UNION SELECT 312 UNION SELECT 313 UNION SELECT 314 UNION SELECT 315 UNION SELECT 316 UNION SELECT 317 UNION SELECT 318 UNION SELECT 319 UNION
    SELECT 320 UNION SELECT 321 UNION SELECT 322 UNION SELECT 323 UNION SELECT 324 UNION SELECT 325 UNION SELECT 326 UNION SELECT 327 UNION SELECT 328 UNION SELECT 329 UNION
    SELECT 330 UNION SELECT 331 UNION SELECT 332 UNION SELECT 333 UNION SELECT 334 UNION SELECT 335 UNION SELECT 336 UNION SELECT 337 UNION SELECT 338 UNION SELECT 339 UNION
    SELECT 340 UNION SELECT 341 UNION SELECT 342 UNION SELECT 343 UNION SELECT 344 UNION SELECT 345 UNION SELECT 346 UNION SELECT 347 UNION SELECT 348 UNION SELECT 349 UNION
    SELECT 350 UNION SELECT 351 UNION SELECT 352 UNION SELECT 353 UNION SELECT 354 UNION SELECT 355 UNION SELECT 356 UNION SELECT 357 UNION SELECT 358 UNION SELECT 359 UNION
    SELECT 360 UNION SELECT 361 UNION SELECT 362 UNION SELECT 363 UNION SELECT 364 UNION SELECT 365
) seq
WHERE DATE_ADD('2023-01-01', INTERVAL seq.seq DAY) <= '2023-12-31';

-- Insertar transacciones de muestra
INSERT INTO dw_financial.fact_transacciones (id_usuario, id_categoria, id_tiempo, monto, tipo_transaccion, descripcion, clasificacion_ia, nivel_riesgo) VALUES
(1, 1, 1, 150.00, 'gasto', 'Supermercado', 'alimentacion', 1),
(1, 2, 2, 50.00, 'gasto', 'Gasolina', 'transporte', 1),
(1, 3, 3, 8000.00, 'gasto', 'Renta', 'vivienda', 1),
(2, 1, 4, 200.00, 'gasto', 'Restaurante', 'alimentacion', 2),
(2, 6, 5, 300.00, 'gasto', 'Cine', 'entretenimiento', 3),
(3, 2, 6, 100.00, 'gasto', 'Uber', 'transporte', 2),
(3, 7, 7, 500.00, 'gasto', 'Ropa', 'ropa', 3),
(4, 4, 8, 1200.00, 'gasto', 'Médico', 'salud', 1),
(4, 1, 9, 80.00, 'gasto', 'Farmacia', 'salud', 1),
(5, 6, 10, 150.00, 'gasto', 'Netflix', 'entretenimiento', 2);

-- Insertar deudas de muestra
INSERT INTO dw_financial.fact_deudas (id_usuario, id_tipo_deuda, id_tiempo, monto_original, saldo_actual, interes, fecha_vencimiento, probabilidad_default, score_credito) VALUES
(1, 1, 1, 5000.00, 3200.00, 24.50, '2024-06-15', 15.50, 750),
(2, 2, 2, 15000.00, 12000.00, 18.00, '2025-03-20', 8.20, 820),
(3, 1, 3, 8000.00, 7500.00, 24.50, '2024-08-10', 25.80, 680),
(4, 3, 4, 500000.00, 480000.00, 8.50, '2040-12-31', 5.20, 720),
(5, 2, 5, 3000.00, 2800.00, 18.00, '2024-11-30', 35.60, 650);

-- Insertar inversiones de muestra
INSERT INTO dw_financial.fact_inversiones (id_usuario, id_tipo_inversion, id_tiempo, monto_invertido, rendimiento_esperado, riesgo, recomendacion_ia, score_recomendacion) VALUES
(1, 1, 1, 10000.00, 3.50, 1, 'conservador', 85),
(2, 2, 2, 50000.00, 8.00, 3, 'moderado', 92),
(3, 3, 3, 25000.00, 12.00, 5, 'agresivo', 78),
(4, 4, 4, 30000.00, 5.50, 2, 'conservador', 88),
(5, 1, 5, 5000.00, 3.50, 1, 'conservador', 82);

-- Mostrar resumen de datos insertados
SELECT 'RESUMEN DE DATOS INSERTADOS' as info;
SELECT 'Usuarios' as tabla, COUNT(*) as registros FROM dw_financial.dim_usuario
UNION ALL
SELECT 'Categorías' as tabla, COUNT(*) as registros FROM dw_financial.dim_categoria
UNION ALL
SELECT 'Tipos de Deuda' as tabla, COUNT(*) as registros FROM dw_financial.dim_tipo_deuda
UNION ALL
SELECT 'Tipos de Inversión' as tabla, COUNT(*) as registros FROM dw_financial.dim_tipo_inversion
UNION ALL
SELECT 'Fechas' as tabla, COUNT(*) as registros FROM dw_financial.dim_tiempo
UNION ALL
SELECT 'Transacciones' as tabla, COUNT(*) as registros FROM dw_financial.fact_transacciones
UNION ALL
SELECT 'Deudas' as tabla, COUNT(*) as registros FROM dw_financial.fact_deudas
UNION ALL
SELECT 'Inversiones' as tabla, COUNT(*) as registros FROM dw_financial.fact_inversiones;

echo "✅ Esquema de base de datos creado exitosamente"
echo "📊 Datos de muestra insertados"
echo "🔗 Conectarse: mysql -u bi_user -p financial_bi"










