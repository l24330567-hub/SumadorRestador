<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

Es una calculadora de 4 bits que suma o resta dos números y muestra el
resultado en un display de 7 segmentos.

Metes dos números (A y B, del 0 al 15), eliges si quieres sumar o restar con
el interruptor M, y puedes agregar un acarreo extra con Cin. El circuito hace
la cuenta, detecta si el resultado es negativo y lo muestra en el display
con su signo "-" si hace falta.

Como el display comparte los mismos cables para todos los dígitos, el circuito
los enciende uno por uno, tan rápido que a la vista parecen encendidos a la
vez (unidades, decenas y signo)

## How to test

Dale reloj y un reset, mueve los interruptores y mira el display.
Por ejemplo: 5 + 3 muestra 08, y 3 - 5 muestra -02.

## External hardware

- 10 interruptores para A, B, Cin y M.
- Un display de 7 segmentos de 4 dígitos.
