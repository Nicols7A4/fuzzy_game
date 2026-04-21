# No librearias
# Caso del avión
# pasos

# MAMDANI
#   - Definir variables lingüisticas de entradas y salida
#   - Construir base de reglas
#   - Fusificar
#   - Razonar
#   - Defusificar



# Varibles

Ve = {
    "Nombre" : "Velocidad",
    "Unidad" : "kmph",
    "Universo" : [0, 1000],
    "Conjuntos" : [
        {
            "conjunto" : "low",
            "rango": [0,450,500],
            "type": "trap-in",
            "fuzzy" : lambda x: 
                1 if x <= 450 
                else (
                    (500-x)/(550-450) if (450 < x and x < 500) 
                    else 0
                )        
        },
        {
            "conjunto" : "ok",
            "rango": [450,550,700],
            "type": "triang", 
            "fuzzy" : lambda x: 
                1 if x == 50 else (
                    (x-450)/(550-450) if (450 < x and x < 550) 
                    else (
                        (700-x)/(700-550) if (500 < x and x < 700) 
                        else 0
                    )     
                )      
        },
        {
            "conjunto" : "high",
            "rango": [550,850,1000],
            "type": "trap-out",
            "fuzzy" : lambda x: 
                1 if 850 <= x 
                else (
                    (850-x)/(850-550) if (550 < x and x < 850) 
                    else 0
                )        
        },
    ]
}

An = {
    "Nombre" : "Ángulo",
    "Unidad" : "grados",
    "Universo" : [-10, 10],
    "Conjuntos" : [
        {
            "conjunto" : "down",
            "rango": [-10,-5,0],
            "type": "trap-in",
            "fuzzy" : lambda x: 
                1 if x <= (-5) 
                else (
                    (0-x)/(0-(-5)) if ((-5) < x and x < 0) 
                    else 0
                )        
        },
        {
            "conjunto" : "level",
            "rango": [-5,0,5],
            "type": "triang", 
            "fuzzy" : lambda x: 
                1 if x == 0 else (
                    (x-(-5))/(0-(-5)) if ((-5) < x and x < 0) 
                    else (
                        (5-x)/(5-0) if (0 < x and x < 5) 
                        else 0
                    )     
                )      
        },
        {
            "conjunto" : "up",
            "rango": [0,5,10],
            "type": "trap-out",
            "fuzzy" : lambda x: 
                1 if 5 <= x 
                else (
                    (5-x)/(5-0) if (0 < x and x < 5) 
                    else 0
                )        
        },
    ]
}

Ps = {
    "Nombre" : "Posición",
    "Unidad" : "cm",
    "Universo" : [0, 10],
    "Conjuntos" : [
        {
            "conjunto" : "low",
            "rango": [0,0,4],
            "type": "trap-in",
            "fuzzy" : lambda x: 
                1 if x <= 0 
                else (
                    (4-x)/(4-0) if (0 < x and x < 4) 
                    else 0
                )        
        },
        {
            "conjunto" : "lm",
            "rango": [2,4,6],
            "type": "triang", 
            "fuzzy" : lambda x: 
                1 if x == 4 else (
                    (x-2)/(4-2) if (2 < x and x < 4) 
                    else (
                        (4-x)/(6-4) if (4 < x and x < 6) 
                        else 0
                    )     
                )      
        },
        {
            "conjunto" : "lm",
            "rango": [2,4,6],
            "type": "triang", 
            "fuzzy" : lambda x: 
                1 if x == 4 else (
                    (x-2)/(4-2) if (2 < x and x < 4) 
                    else (
                        (4-x)/(6-4) if (4 < x and x < 6) 
                        else 0
                    )     
                )      
        },
        {
            "conjunto" : "m",
            "rango": [4,6,8],
            "type": "triang", 
            "fuzzy" : lambda x: 
                1 if x == 6 else (
                    (x-4)/(6-4) if (4 < x and x < 6) 
                    else (
                        (8-x)/(8-6) if (6 < x and x < 8) 
                        else 0
                    )     
                )      
        },
        {
            "conjunto" : "hm",
            "rango": [6,8,10],
            "type": "triang", 
            "fuzzy" : lambda x: 
                1 if x == 8 else (
                    (x-6)/(8-6) if (6 < x and x < 8) 
                    else (
                        (10-x)/(10-8) if (8 < x and x < 10) 
                        else 0
                    )     
                )      
        },
        {
            "conjunto" : "hight",
            "rango": [8,10,10],
            "type": "trap-out",
            "fuzzy" : lambda x: 
                1 if 10 <= x 
                else (
                    (10-x)/(10-8) if (8 < x and x < 10) 
                    else 0
                )        
        },
    ]
}


reglas = [
    {
        "Ve": "high", "An": "up", "operacion": "AND", "r": "lm", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "high", "An": "level", "operacion": "AND", "r": "lm", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "high", "An": "down", "operacion": "AND", "r": "low", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "ok", "An": "up", "operacion": "AND", "r": "hm", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "ok", "An": "level", "operacion": "AND", "r": "m", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "ok", "An": "down", "operacion": "AND", "r": "lm", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "high", "An": "up", "operacion": "AND", "r": "h", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "high", "An": "level", "operacion": "AND", "r": "hm", "f": 
            lambda x,y: min(x,y) 
    },
    {
        "Ve": "high", "An": "down", "operacion": "AND", "r": "hm", "f": 
            lambda x,y: min(x,y) 
    },

]


def fuzzy(x, Vr):
    print("Value: ", x)
    for conjunto in Vr["Conjuntos"]:
        # print (conjunto["rango"])
        # print ( conjunto['conjunto'], end=": ")
        valido = conjunto["rango"][0] <= x and x <= conjunto["rango"][-1]
        # print (valido)
        
        if valido: 
            print("Conjunto: ", conjunto['conjunto'])
            print(conjunto['fuzzy'](x))



print(Ve)
fuzzy(515, Ve)
print("\n-----------------\n")
fuzzy(-2.5, An)

