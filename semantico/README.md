# Analizador semantico por consola

Proyecto en un solo archivo: [main.py](main.py).

## Ejecutar

Desde PowerShell:

```powershell
python main.py
```

El programa primero te pedira la expresion y despues mostrara:

- Los componentes de la expresion
- El analisis semantico
- Los errores detectados por categoria
- La tabla de simbolos

## Sintaxis soportada

- Declaracion de variables: `var a = 10`
- Asignacion: `a = 20`
- Bloques de ambito: `{ ... }`
- Operaciones: `+`, `-`, `*`, `/`
- Cadenas de texto: `"hola"`
- Llamadas a funciones: `suma(2, 3)`, `raiz(9)`, `concat("a", "b")`

## Ejemplo

```text
var a = 5; var b = a + 3; suma(a, b); { var c = "hola"; concat(c, " mundo"); }
```

## Errores que detecta

- Errores de tipos
- Declaraciones múltiples
- Variables no declaradas
- Errores de ámbito
- Incompatibilidades en funciones
- Operaciones no válidas
