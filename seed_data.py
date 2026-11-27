"""
Datos iniciales de Samario Fair Price.

IMPORTANTE: todos los precios son REFERENCIAS ESTIMADAS (no oficiales), en pesos
colombianos (COP). La app lo indica de forma visible al usuario. El administrador
puede actualizarlos desde el panel /admin.
"""

# kind = tipo de ilustracion que se muestra si la zona no tiene foto propia.
ZONES = [
    {
        "slug": "rodadero", "kind": "beach", "lat": 11.2048, "lng": -74.2268,
        "name_es": "El Rodadero", "name_en": "El Rodadero",
        "desc_es": "La playa más concurrida de la ciudad: carpas, restaurantes y lanchas.",
        "desc_en": "The city's busiest beach: tents, restaurants and boat rides.",
    },
    {
        "slug": "centro", "kind": "city", "lat": 11.2422, "lng": -74.2118,
        "name_es": "Centro Histórico", "name_en": "Historic Center",
        "desc_es": "Catedral, Camellón de la Bahía, Parque de los Novios y vida nocturna.",
        "desc_en": "Cathedral, bay promenade, Parque de los Novios and nightlife.",
    },
    {
        "slug": "taganga", "kind": "bay", "lat": 11.2668, "lng": -74.1905,
        "name_es": "Taganga", "name_en": "Taganga",
        "desc_es": "Pueblo de pescadores, buceo y lanchas hacia playas cercanas.",
        "desc_en": "Fishing village, diving and boats to nearby beaches.",
    },
    {
        "slug": "playa-blanca", "kind": "beach", "lat": 11.1975, "lng": -74.2390,
        "name_es": "Playa Blanca", "name_en": "Playa Blanca",
        "desc_es": "Playa de arena clara a la que se llega en lancha desde El Rodadero.",
        "desc_en": "Light-sand beach reached by boat from El Rodadero.",
    },
    {
        "slug": "minca", "kind": "mountain", "lat": 11.1435, "lng": -74.1185,
        "name_es": "Minca", "name_en": "Minca",
        "desc_es": "Montaña, café, cascadas y aves en la Sierra Nevada.",
        "desc_en": "Mountains, coffee, waterfalls and birds in the Sierra Nevada.",
    },
    {
        "slug": "tayrona", "kind": "jungle", "lat": 11.3075, "lng": -74.0310,
        "name_es": "Tayrona (El Zaino)", "name_en": "Tayrona (El Zaino)",
        "desc_es": "Entrada principal al Parque Tayrona: transporte y alimentación.",
        "desc_en": "Main entrance to Tayrona Park: transport and food.",
    },
    {
        "slug": "aeropuerto", "kind": "airport", "lat": 11.1196, "lng": -74.2306,
        "name_es": "Aeropuerto Simón Bolívar", "name_en": "Simón Bolívar Airport",
        "desc_es": "Llegada a la ciudad: taxis hacia los principales sectores.",
        "desc_en": "Arrival point: taxis to the main areas.",
    },
]

# (zona, categoria, nombre_es, nombre_en, detalle_es, detalle_en, minimo, maximo)
# Categorias: transporte, playa, comida, tours
ITEMS = [
    # Aeropuerto
    ("aeropuerto", "transporte", "Taxi aeropuerto → El Rodadero", "Taxi airport → El Rodadero",
     "Trayecto por vehículo, no por persona.", "Per vehicle, not per person.", 25000, 35000),
    ("aeropuerto", "transporte", "Taxi aeropuerto → Centro Histórico", "Taxi airport → Historic Center",
     "Trayecto por vehículo, no por persona.", "Per vehicle, not per person.", 40000, 55000),
    ("aeropuerto", "transporte", "Taxi aeropuerto → Taganga", "Taxi airport → Taganga",
     "Trayecto por vehículo, no por persona.", "Per vehicle, not per person.", 50000, 70000),
    # El Rodadero
    ("rodadero", "transporte", "Taxi El Rodadero → Centro Histórico", "Taxi El Rodadero → Historic Center",
     "Trayecto por vehículo.", "Per vehicle.", 20000, 28000),
    ("rodadero", "transporte", "Lancha El Rodadero ⇄ Playa Blanca", "Boat El Rodadero ⇄ Playa Blanca",
     "Ida y vuelta, por persona.", "Round trip, per person.", 20000, 30000),
    ("rodadero", "playa", "Carpa con 2 sillas (día)", "Tent with 2 chairs (full day)",
     "Alquiler por todo el día.", "Rental for the whole day.", 30000, 50000),
    ("rodadero", "comida", "Almuerzo típico de pescado", "Typical fish lunch",
     "Pescado frito, arroz de coco, patacón y ensalada.", "Fried fish, coconut rice, plantain and salad.", 35000, 55000),
    ("rodadero", "comida", "Coco frío", "Cold coconut",
     "Coco entero para beber en la playa.", "Whole coconut to drink on the beach.", 6000, 10000),
    ("rodadero", "comida", "Cerveza nacional en la playa", "Local beer on the beach",
     "Lata o botella individual.", "Single can or bottle.", 5000, 8000),
    ("rodadero", "tours", "Masaje en la playa (30 min)", "Beach massage (30 min)",
     "Servicio informal en la arena.", "Informal service on the sand.", 40000, 70000),
    # Playa Blanca
    ("playa-blanca", "playa", "Carpa con 2 sillas (día)", "Tent with 2 chairs (full day)",
     "Alquiler por todo el día.", "Rental for the whole day.", 40000, 60000),
    ("playa-blanca", "comida", "Almuerzo típico de pescado", "Typical fish lunch",
     "Pescado frito, arroz de coco, patacón y ensalada.", "Fried fish, coconut rice, plantain and salad.", 40000, 65000),
    ("playa-blanca", "comida", "Agua en botella (600 ml)", "Bottled water (600 ml)",
     "Botella individual.", "Single bottle.", 3000, 5000),
    # Centro
    ("centro", "transporte", "Taxi Centro → Taganga", "Taxi Center → Taganga",
     "Trayecto por vehículo.", "Per vehicle.", 15000, 22000),
    ("centro", "comida", "Almuerzo ejecutivo (corrientazo)", "Set lunch (corrientazo)",
     "Sopa, plato fuerte y bebida.", "Soup, main dish and drink.", 15000, 22000),
    ("centro", "comida", "Almuerzo típico de pescado", "Typical fish lunch",
     "Restaurante sencillo.", "Casual restaurant.", 25000, 45000),
    ("centro", "comida", "Jugo natural", "Fresh juice",
     "Vaso en puesto o cafetería.", "Glass at a stand or café.", 4000, 7000),
    # Taganga
    ("taganga", "tours", "Lancha Taganga ⇄ Playa Grande", "Boat Taganga ⇄ Playa Grande",
     "Ida y vuelta, por persona.", "Round trip, per person.", 20000, 35000),
    ("taganga", "comida", "Almuerzo típico de pescado", "Typical fish lunch",
     "Pescado frito, arroz de coco, patacón y ensalada.", "Fried fish, coconut rice, plantain and salad.", 30000, 50000),
    ("taganga", "tours", "Snorkel guiado (medio día)", "Guided snorkeling (half day)",
     "Incluye equipo básico.", "Basic gear included.", 70000, 120000),
    # Minca
    ("minca", "transporte", "Colectivo Santa Marta → Minca", "Shared ride Santa Marta → Minca",
     "Por persona, un trayecto.", "Per person, one way.", 10000, 15000),
    ("minca", "transporte", "Mototaxi Minca → Pozo Azul", "Moto-taxi Minca → Pozo Azul",
     "Por persona, un trayecto.", "Per person, one way.", 10000, 15000),
    ("minca", "comida", "Almuerzo en restaurante local", "Lunch at a local restaurant",
     "Plato del día.", "Dish of the day.", 25000, 40000),
    ("minca", "tours", "Tour de café (finca)", "Coffee farm tour",
     "Recorrido guiado con degustación.", "Guided tour with tasting.", 40000, 70000),
    # Tayrona
    ("tayrona", "transporte", "Bus Santa Marta → El Zaino", "Bus Santa Marta → El Zaino",
     "Por persona, desde el mercado público.", "Per person, from the public market.", 9000, 14000),
    ("tayrona", "comida", "Almuerzo cerca de la entrada", "Lunch near the entrance",
     "Plato típico en restaurantes de la vía.", "Typical dish at roadside restaurants.", 25000, 45000),
]

CATEGORIES = ["transporte", "playa", "comida", "tours"]
