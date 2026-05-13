# Analizador sintactico por consola

Proyecto en un solo archivo: [main.py](main.py).

## Ejecutar

Desde PowerShell:

```powershell
python main.py
```

El programa pedira una expresion y luego mostrara:

- Los componentes de la expresion
- El arbol sintactico generado
- Un mensaje indicando si la sintaxis es correcta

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

## Que valida

- Estructura correcta de sentencias
- Uso correcto de parentesis, llaves y punto y coma
- Expresiones bien formadas
- Llamadas a funciones con la sintaxis correcta
