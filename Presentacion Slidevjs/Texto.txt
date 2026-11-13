---
theme: seriph
title: Fundamentos de Programación
info: Conceptos esenciales con C, Java y Python
class: text-center
transition: slide-left
---

# Fundamentos de Programación

## Conceptos esenciales con C, Java y Python

Introducción a los algoritmos, las variables, las estructuras de control y las funciones.

---




# 1. Panorama general

---

# ¿Qué es un programa?

Un **programa informático** es un conjunto de instrucciones que una computadora ejecuta para realizar una tarea.

- El código fuente contiene las instrucciones escritas por el programador.
- Cada lenguaje tiene reglas propias.
- El software permite realizar tareas mediante programas.

**Ejemplo:** una receta indica pasos para preparar un platillo; un programa indica pasos para realizar una tarea informática.

---

# ¿Qué es la programación?

La **programación** consiste en diseñar, escribir, probar y corregir instrucciones para resolver problemas.

- **C:** utilizado en sistemas y software de bajo nivel.
- **Java:** utilizado en aplicaciones y sistemas empresariales.
- **Python:** lenguaje de sintaxis legible y uso general.
- **C++:** utilizado en videojuegos y software de alto rendimiento.

Aunque los lenguajes son diferentes, comparten muchos fundamentos.

---

# ¿Qué es un algoritmo?

Un **algoritmo** es una secuencia finita y ordenada de pasos para resolver un problema.

Para construirlo:

1. Identificar el problema.
2. Determinar los datos de entrada.
3. Establecer los pasos necesarios.
4. Considerar las condiciones.
5. Definir el resultado esperado.

**Ejemplo:** para encontrar el número mayor, se comparan los valores uno por uno y se conserva el mayor encontrado.

---



# 2. Entorno de programación

---

# Herramientas para programar

| Herramienta | Función |
|---|---|
| Editor | Escribir y guardar el código. |
| Compilador | Traducir el código a otra forma ejecutable. |
| Intérprete | Ejecutar instrucciones mediante un entorno de ejecución. |
| Terminal | Ejecutar comandos y observar resultados. |
| Depurador | Ayudar a localizar errores. |

Las herramientas dependen del lenguaje utilizado.

---

# Compiladores e intérpretes

**C:** normalmente se compila a código ejecutable.

**Java:** se compila a bytecode, que se ejecuta mediante la máquina virtual de Java.

**Python:** suele ejecutarse mediante su intérprete y utiliza bytecode internamente en las implementaciones habituales.

Los tres lenguajes permiten desarrollar programas, pero sus procesos de ejecución son diferentes.

---

# La sintaxis de un lenguaje

La **sintaxis** establece las reglas para escribir instrucciones correctamente.

En C y Java se utilizan llaves para delimitar bloques. En Python, la indentación cumple esa función.

```c
#include <stdio.h>

int main(void) {
    printf("Hola, mundo!\n");
    return 0;
}
```

```python
print("Hola, mundo!")
```

Ambos programas muestran un mensaje en pantalla.

---

# Partes de un programa en C

```c
#include <stdio.h>

int main(void) {
    printf("Hola, mundo!\n");
    return 0;
}
```

- `#include <stdio.h>` permite utilizar funciones de entrada y salida.
- `main()` es el punto de entrada habitual.
- `{ }` delimitan el bloque de instrucciones.
- `printf()` muestra información.
- `return 0;` indica una finalización normal.

Los comentarios sirven para documentar el código y no se ejecutan como instrucciones.

---


# 3. Variables y tipos de datos

---

# ¿Qué es una variable?

Una **variable** es un nombre asociado a un valor que el programa puede utilizar.

En C:

```c
int edad = 17;
```

En Python:

```python
edad = 17
```

Las variables permiten almacenar, consultar y modificar información durante la ejecución.

---

# Tipos de datos

| Tipo | Ejemplo | Uso |
|---|---|---|
| Entero | `17` | Representar cantidades enteras. |
| Decimal | `1.77` | Representar medidas. |
| Carácter | `'A'` | Representar un símbolo individual. |
| Cadena | `"Hola"` | Representar texto. |
| Booleano | `True` / `False` | Representar condiciones lógicas. |

Los tipos disponibles y sus características dependen del lenguaje.

---

# Tipos de datos en Python

Python determina el tipo de dato según el valor asignado.

```python
edad = 17
estatura = 1.79
nombre = "Randy"
activo = True

print(edad)
print(estatura)
print(nombre)
print(activo)
```

- `int`: números enteros.
- `float`: números de punto flotante.
- `str`: cadenas de texto.
- `bool`: valores lógicos.

---

# Asignación de variables

El operador `=` asigna un valor. El operador `==` compara si dos valores son iguales.

```python
a = 6
b = 7
suma = a + b

print("Suma:", suma)
```

Resultado:

```text
Suma: 13
```

También existen operadores como `+=`, `-=`, `*=` y `/=` para actualizar variables.

---

# Reglas para nombrar variables

- Utilizar nombres descriptivos.
- No comenzar con un número.
- Evitar espacios en los nombres.
- No utilizar palabras reservadas.
- Mantener un estilo consistente.

**Ejemplos:** `edad`, `promedio`, `numero1`, `total_ventas`.

---


# 4. Operadores y decisiones

---

# Operadores aritméticos

| Operador | Operación | Ejemplo |
|---|---|---|
| `+` | Suma | `8 + 2 = 10` |
| `-` | Resta | `8 - 2 = 6` |
| `*` | Multiplicación | `8 * 2 = 16` |
| `/` | División | `8 / 2 = 4` |
| `%` | Residuo | `8 % 3 = 2` |

En C y Java, la división entre enteros puede descartar la parte decimal. En Python, `/` realiza división y `//` realiza división de piso.

---

# Operadores relacionales y lógicos

Los operadores relacionales comparan valores:

- `==`: igual.
- `!=`: diferente.
- `>` y `<`: mayor y menor.
- `>=` y `<=`: mayor o igual y menor o igual.

Los operadores lógicos combinan condiciones:

| Operación | C / Java | Python |
|---|---|---|
| Y | `&&` | `and` |
| O | `||` | `or` |
| Negación | `!` | `not` |

---

# Decisiones con `if` y `else`

Las condiciones permiten elegir qué instrucciones ejecutar.

```python
nota = 85

if nota >= 70:
    print("Aprobado")
else:
    print("No aprobado")
```

Si la condición es verdadera, se ejecuta el bloque `if`. De lo contrario, se ejecuta `else`.

Para varias alternativas se utiliza `elif` en Python o `else if` en C y Java.

---

# Ejemplo de condiciones múltiples

```python
nota = 85

if nota >= 90:
    print("Excelente")
elif nota >= 70:
    print("Aprobado")
else:
    print("Necesita mejorar")
```

Las condiciones se evalúan en orden. Se ejecuta el primer bloque cuya condición sea verdadera.

---

# La estructura `switch`

En C y Java, `switch` permite elegir entre distintas alternativas.

```c
switch (opcion) {
    case 1:
        printf("Iniciar\n");
        break;
    case 2:
        printf("Salir\n");
        break;
    default:
        printf("Opcion no valida\n");
}
```

- `case`: define una alternativa.
- `break`: termina el caso actual.
- `default`: se ejecuta si no coincide ningún caso.

Python permite utilizar `if/elif/else` o `match` en versiones modernas.

---


# 5. Ciclos o bucles

---

# ¿Qué es un ciclo?

Un **ciclo** repite un bloque de instrucciones.

Se utiliza para:

- Procesar listas.
- Repetir cálculos.
- Contar eventos.
- Recorrer arreglos.
- Automatizar tareas.

Es importante establecer una condición de salida para evitar ciclos infinitos.

---

# Ciclo `while`

Repite las instrucciones mientras la condición sea verdadera.

```python
i = 0

while i < 5:
    print(i)
    i += 1
```

Salida:

```text
0
1
2
3
4
```

Cuando `i` llega a `5`, la condición deja de cumplirse y el ciclo termina.

---

# Ciclo `for`

En Python, `for` permite recorrer secuencias o rangos.

```python
for i in range(5):
    print(i)
```

El resultado es `0, 1, 2, 3, 4`. El límite final de `range(5)` no se incluye.

En C:

```c
for (int i = 0; i < 5; i++) {
    printf("%d\n", i);
}
```

---

# `break`, `continue` y `do...while`

- `break` termina inmediatamente el ciclo actual.
- `continue` pasa a la siguiente iteración.
- `do...while` ejecuta el bloque al menos una vez antes de comprobar la condición.

C y Java incluyen `do...while`. Python no lo incluye como estructura nativa.

---


# 6. Números y caracteres

---

# Operaciones matemáticas

En C, la biblioteca `math.h` incluye funciones matemáticas.

| Función | Uso |
|---|---|
| `sqrt(x)` | Raíz cuadrada. |
| `pow(x, y)` | Potencia. |
| `sin(x)` | Seno. |
| `cos(x)` | Coseno. |
| `log(x)` | Logaritmo natural. |
| `floor(x)` | Redondeo hacia abajo. |

Para utilizar estas funciones se incluye `#include <math.h>`.

---

# Formato de números

En C:

```c
float precio = 230.47f;
printf("%.2f\n", precio);
```

En Python:

```python
precio = 230.47
print(f"{precio:.2f}")
```

Ambos ejemplos muestran dos cifras decimales. El formato de salida no cambia necesariamente la precisión interna del valor.

---

# Caracteres y secuencias de escape

Las secuencias de escape representan caracteres especiales dentro de cadenas.

| Secuencia | Significado |
|---|---|
| `\n` | Nueva línea. |
| `\t` | Tabulación. |
| `\\` | Barra invertida. |
| `\"` | Comilla doble. |

Ejemplo:

```python
print("Primera linea\nSegunda linea")
```

El resultado aparece en dos líneas diferentes.

---

# 7. Arreglos, listas y cadenas

---

# Arreglos en C

Un **arreglo** almacena varios valores del mismo tipo bajo un mismo nombre.

```c
int numeros[5] = {10, 20, 30, 40, 50};

printf("%d\n", numeros[0]);
printf("%d\n", numeros[4]);
```

Los índices comienzan en `0`, por lo que las posiciones son `0`, `1`, `2`, `3` y `4`.

Acceder fuera de los límites puede provocar errores.

---

# Recorrer un arreglo

```c
int numeros[5] = {10, 20, 30, 40, 50};

for (int i = 0; i < 5; i++) {
    printf("%d\n", numeros[i]);
}
```

- `i` representa la posición actual.
- `numeros[i]` accede al valor de esa posición.
- El ciclo recorre todos los elementos.

---

# Listas en Python

Las listas almacenan secuencias ordenadas y modificables.

```python
numeros = [10, 20, 30, 40, 50]

numeros.append(60)

print(numeros[0])
print(len(numeros))

for numero in numeros:
    print(numero)
```

- `append()` agrega un elemento.
- `len()` devuelve la cantidad de elementos.
- Los índices comienzan en `0`.

---

# Cadenas de texto

Una **cadena** es una secuencia de caracteres.

```python
texto = "Hola"

print(texto)
print(texto[0])
print(len(texto))
```

Salida:

```text
Hola
H
4
```

C utiliza tradicionalmente arreglos de caracteres terminados en `'\0'`. Java utiliza `String` y Python utiliza `str`.

---

# Operaciones con cadenas

```python
nombre = "Ana"
mensaje = "Hola, " + nombre

print(mensaje)

texto = "Programacion"
print(texto[0])
print(texto[0:7])
```

Las operaciones habituales incluyen concatenar, acceder a caracteres, extraer subcadenas y consultar la longitud.

En Python, las cadenas son inmutables: las operaciones producen nuevas cadenas en lugar de modificar sus caracteres directamente.

---


# 8. Funciones

---

# ¿Qué es una función?

Una **función** es un bloque de código que realiza una tarea específica.

Ventajas:

- Reduce la repetición de código.
- Mejora la organización.
- Facilita las pruebas.
- Ayuda a detectar errores.
- Permite reutilizar soluciones.

---

# Funciones en Python

```python
def sumar(a, b):
    resultado = a + b
    return resultado

total = sumar(10, 20)
print(total)
```

Resultado:

```text
30
```

- `def` define la función.
- `a` y `b` son parámetros.
- `return` devuelve el resultado.
- `sumar(10, 20)` llama a la función.

---

# Funciones en C y Java

En C:

```c
int sumar(int a, int b) {
    return a + b;
}
```

En Java:

```java
static int sumar(int a, int b) {
    return a + b;
}
```

En Java, las funciones definidas dentro de una clase suelen llamarse **métodos**.

En ambos ejemplos se reciben dos números y se devuelve su suma.

---

# Parámetros y retorno

```python
def es_par(numero):
    return numero % 2 == 0

print(es_par(8))
print(es_par(7))
```

Salida:

```text
True
False
```

Una función puede recibir datos, procesarlos y devolver un resultado. Es recomendable que tenga una responsabilidad clara y un nombre descriptivo.

---


# 9. Entrada y salida de archivos

---

# ¿Qué es File I/O?

La entrada y salida de archivos permite leer información guardada o escribir datos.

Pasos generales:

1. Abrir el archivo.
2. Leer o escribir información.
3. Cerrar el archivo correctamente.

Los archivos permiten conservar textos, configuraciones, registros y datos de aplicaciones.

---

# Modos de apertura en Python

| Modo | Significado |
|---|---|
| `"r"` | Leer un archivo existente. |
| `"w"` | Crear o sobrescribir un archivo. |
| `"a"` | Agregar contenido al final. |
| `"rb"` | Leer en modo binario. |
| `"r+"` | Leer y escribir un archivo existente. |

Hay que tener cuidado con `"w"`, porque puede reemplazar el contenido anterior.

---

# Leer y escribir archivos

```python
with open("datos.txt", "w", encoding="utf-8") as archivo:
    archivo.write("Hola, archivo!\n")

with open("datos.txt", "r", encoding="utf-8") as archivo:
    contenido = archivo.read()

print(contenido)
```

`with` administra el archivo y permite que se cierre al finalizar el bloque.

---

# Archivos en C y Java

**C:** utiliza funciones como `fopen()`, `fprintf()`, `fgets()` y `fclose()`.

**Java:** ofrece herramientas en `java.io` y `java.nio.file`.

Buenas prácticas:

- Comprobar rutas y permisos.
- Manejar posibles errores.
- Cerrar los recursos correctamente.
- Evitar sobrescribir información importante.

---


# 10. Integración y buenas prácticas

---

# Cómo se conectan los conceptos

Un programa combina distintos elementos:

1. **Variables:** almacenan información.
2. **Operadores:** realizan cálculos y comparaciones.
3. **Condiciones:** permiten tomar decisiones.
4. **Ciclos:** repiten instrucciones.
5. **Funciones:** organizan tareas.
6. **Archivos:** conservan información.

Estos componentes trabajan juntos para resolver problemas.

---

# Ejemplo integrador en Python

```python
def calcular_promedio(notas):
    total = 0

    for nota in notas:
        total += nota

    return total / len(notas)

notas = [80, 90, 75]
promedio = calcular_promedio(notas)

print(f"Promedio: {promedio:.2f}")

if promedio >= 70:
    print("Aprobado")
else:
    print("No aprobado")
```

Este programa combina listas, variables, funciones, ciclos, operaciones y condiciones.

---

# Buenas prácticas

- Utilizar nombres claros.
- Mantener una indentación consistente.
- Dividir problemas grandes en partes pequeñas.
- Comentar el código cuando sea necesario.
- Probar con distintos datos.
- Leer los mensajes de error.
- Evitar repetir instrucciones innecesariamente.
- Guardar copias de los archivos importantes.

Un código claro es más fácil de comprender, corregir y mantener.

---

# Conclusiones

Los fundamentos de programación permiten convertir problemas en instrucciones que una computadora puede ejecutar.

Los algoritmos, las variables, los operadores, las condiciones, los ciclos, las listas, las funciones y los archivos son conceptos esenciales en numerosos lenguajes.

La práctica constante permite comprenderlos y aplicarlos en proyectos cada vez más complejos.

---

# Fuente de consulta

**Computer Programming Tutorial — Tutorials Point**

Material introductorio sobre lenguajes, sintaxis, tipos de datos, estructuras de control, funciones y archivos.

Esta presentación resume conceptos generales y contiene ejemplos didácticos en C, Java y Python.

---

# El profe es un crack
