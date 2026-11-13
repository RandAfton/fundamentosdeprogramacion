
#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#endif

#define FILAS 20
#define COLUMNAS 80

char niveles_sombreado[4] = {' ', '\xB0', '\xB2', '\xDB'};

/* Limpiar pantalla */
void limpiar() {
    #ifdef _WIN32
        system("cls");
    #else
        system("clear");
    #endif
}

/* Dibujar balon solido 3D */
void dibujar_balon_solido(char lienzo[FILAS][COLUMNAS],
                          int cx, int cy, double rotacion) {

    int radio;
    int dy, dx;
    int px, py, nivel;

    double dist_x, dist_y;
    double dist_cuadrada;
    double luz_x, luz_y;
    double z, intensidad;
    double angulo, patron_manchas;
    double valor_final;

    radio = 5;

    for (dy = -radio; dy <= radio; dy++) {
        for (dx = -radio * 2; dx <= radio * 2; dx++) {

            px = cx + dx;
            py = cy + dy;

            if (px >= 0 && px < COLUMNAS &&
                py >= 0 && py < FILAS) {

                /* Forma circular */
                dist_x = dx / 2.0;
                dist_y = dy;

                dist_cuadrada = dist_x * dist_x +
                                dist_y * dist_y;

                if (dist_cuadrada <= radio * radio) {

                    /* Iluminacion 3D */
                    luz_x = -0.6;
                    luz_y = -0.6;

                    z = sqrt(1.0 -
                        (dist_x / radio) * (dist_x / radio) -
                        (dist_y / radio) * (dist_y / radio));

                    intensidad =
                        (dist_x / radio) * luz_x +
                        (dist_y / radio) * luz_y +
                        z * 0.8;

                    /* Patron de pentagonos */
                    angulo = atan2(dist_y, dist_x) + rotacion;

                    patron_manchas =
                        sin(angulo * 5) *
                        cos(dist_cuadrada * 0.8);

                    /* Combinar iluminacion y manchas */
                    if (patron_manchas > 0.2) {
                        valor_final = intensidad * 0.3;
                    } else {
                        valor_final = intensidad;
                    }

                    /* Convertir intensidad a sombreado */
                    nivel = (int)(valor_final * 3.5);

                    if (nivel < 0)
                        nivel = 0;

                    if (nivel > 3)
                        nivel = 3;

                    lienzo[py][px] = niveles_sombreado[nivel];
                }
            }
        }
    }
}

/* Dibujar suelo */
void dibujar_suelo(char lienzo[FILAS][COLUMNAS]) {

    int j;

    for (j = 0; j < COLUMNAS; j++) {
        lienzo[FILAS - 2][j] = '_';
    }
}

/* Imprimir lienzo */
void imprimir_lienzo(char lienzo[FILAS][COLUMNAS]) {

    int i, j;

    printf("\n");

    for (i = 0; i < FILAS; i++) {

        printf("      ");

        for (j = 0; j < COLUMNAS; j++) {
            printf("%c", lienzo[i][j]);
        }

        printf("\n");
    }
}

/* Programa principal */
int main() {

    char lienzo[FILAS][COLUMNAS];

    int x, y;
    int i, j;
    int direccion;

    double rotacion;

    x = 10;
    y = FILAS / 2;
    rotacion = 0;
    direccion = 1;

    printf(">>> BALON SOLIDO 3D <<<\n");
    printf("Presiona Ctrl+C para detener\n\n");

    #ifdef _WIN32
        Sleep(1000);
    #else
        sleep(1);
    #endif

    while (1) {

        limpiar();

        /* Limpiar lienzo */
        for (i = 0; i < FILAS; i++) {
            for (j = 0; j < COLUMNAS; j++) {
                lienzo[i][j] = ' ';
            }
        }

        dibujar_suelo(lienzo);

        dibujar_balon_solido(lienzo, x, y, rotacion);

        printf("      POSICION: %d\n", x);

        imprimir_lienzo(lienzo);

        /* Movimiento */
        x += direccion * 2;

        rotacion += 0.25 * direccion;

        if (x >= COLUMNAS - 12) {
            direccion = -1;
        }
        else if (x <= 10) {
            direccion = 1;
        }

        #ifdef _WIN32
            Sleep(70);
        #else
            usleep(70000);
        #endif
    }

    return 0;
}

