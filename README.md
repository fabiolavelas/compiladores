# Proyecto de Compiladores

Este proyecto incluye tres etapas del compilador:

- Analisis lexico
- Analisis sintactico
- Analisis semantico

Ademas, incluye una interfaz visual en patron MVC para elegir que etapa ejecutar.

## Requisitos

- Python 3.10 o superior
- Sistema operativo Windows, Linux o macOS

## Estructura principal

- `compiladores.py`: modulo de analisis lexico
- `sintactico/main.py`: analizador sintactico
- `semantico/main.py`: analizador semantico
- `interfaz_compiladores.py`: interfaz visual (MVC)

## Pasos para ejecutar (recomendado: interfaz visual)

1. Abre una terminal en la carpeta del proyecto.
2. (Opcional) Crea un entorno virtual:

```powershell
python -m venv .venv
```

3. Activa el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

4. Ejecuta la interfaz:

```powershell
python interfaz_compiladores.py
```

5. En la ventana:
   - Escribe tu codigo o expresion de entrada.
   - Selecciona la etapa: Lexico, Sintactico o Semantico.
   - Haz clic en **Analizar**.
   - Revisa el resultado en el panel de salida.

## Ejecutar por consola (modulos individuales)

### 1) Analizador lexico

```powershell
python compiladores.py
```

- Escribe una entrada.
- Para salir, escribe `salir`.

### 2) Analizador sintactico

```powershell
python sintactico/main.py
```

Puedes pasar la expresion directamente:

```powershell
python sintactico/main.py "var a = 5; var b = a + 3;"
```

### 3) Analizador semantico

```powershell
python semantico/main.py
```

Tambien puedes pasar la entrada por argumento:

```powershell
python semantico/main.py "var a = 5; a = a + 2;"
```

## Ejemplo de entrada

```text
var a = 5; var b = a + 3; suma(a, b); { var c = "hola"; concat(c, " mundo"); }
```

## Solucion de problemas

- Si PowerShell bloquea la activacion del entorno virtual, ejecuta:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

- Si no abre la interfaz visual, revisa que Tkinter este disponible en tu instalacion de Python.
