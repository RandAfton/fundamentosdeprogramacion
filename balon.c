#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <math.h>

#define FILAS 20
#define COLUMNAS 80

void limpiar() {
    #ifdef _WIN32
        system("cls");
    #else
        system("clear");
    #endif
}

// Niveles de sombreado SÓLIDOS (Sin puntos ni asteriscos)
// 0: Vacío, 1: Gris Claro, 2: Gris Medio, 3: Negro Sólido
char niveles_sombreado[4] = {' ', '\xB0', '\xB2', '\xDB'};

void dibujar_balon_solido(char lienzo[FILAS][COLUMNAS], int cx, int cy, double rotacion) {
    int radio = 5; 
    
    for (int dy = -radio; dy <= radio; dy++) {
        for (int dx = -radio * 2; dx <= radio * 2; dx++) {
            
            int px = cx + dx;
            int py = cy + dy;
            
            if (px >= 0 && px < COLUMNAS && py >= 0 && py < FILAS) {
                
                // 1. FORMA CIRCULAR ESTRICTA
                double dist_x = dx / 2.0; // Ajuste de aspecto
                double dist_y = dy;
                double dist_cuadrada = dist_x*dist_x + dist_y*dist_y;
                
                if (dist_cuadrada <= radio*radio) {
                    
                    // 2. ILUMINACIÓN 3D (Para dar volumen esférico)
                    // Luz viene de arriba-izquierda
                    double luz_x = -0.6;
                    double luz_y = -0.6;
                    
                    // Calcular normal Z (profundidad de la esfera)
                    double z = sqrt(1.0 - (dist_x/radio)*(dist_x/radio) - (dist_y/radio)*(dist_y/radio));
                    
                    // Intensidad de luz base (0.0 a 1.0)
                    double intensidad = (dist_x/radio)*luz_x + (dist_y/radio)*luz_y + z * 0.8;
                    
                    // 3. PATRÓN DE PENTÁGONOS (Los parches negros)
                    double angulo = atan2(dist_y, dist_x) + rotacion;
                    
                    // Función matemática para crear 5 manchas oscuras distribuidas
                    double patron_manchas = sin(angulo * 5) * cos(dist_cuadrada * 0.8);
                    
                    // Combinar iluminación con el patrón de manchas
                    // Si es mancha (patron > 0.2), oscurecemos mucho. Si no, usamos la luz normal.
                    double valor_final;
                    
                    if (patron_manchas > 0.2) {
                        // Es un PENTÁGONO NEGRO
                        // Aún aplicamos un poco de luz para que no sea plano total
                        valor_final = intensidad * 0.3; 
                    } else {
                        // Es CUERO BLANCO
                        valor_final = intensidad;
                    }
                    
                    // Mapear valor final (0.0 - 1.0) a nuestros 4 niveles sólidos
                    int nivel = (int)(valor_final * 3.5);
                    if (nivel < 0) nivel = 0;
                    if (nivel > 3) nivel = 3;
                    
                    lienzo[py][px] = niveles_sombreado[nivel];
                    
                }
            }
        }
    }
}

void dibujar_suelo(char lienzo[FILAS][COLUMNAS]) {
    for(int j = 0; j < COLUMNAS; j++) {
        lienzo[FILAS-2][j] = '_';
    }
}

void imprimir_lienzo(char lienzo[FILAS][COLUMNAS]) {
    printf("\n");
    for(int i = 0; i < FILAS; i++) {
        printf("      "); 
        for(int j = 0; j < COLUMNAS; j++) {
            printf("%c", lienzo[i][j]);
        }
        printf("\n");
    }
}

int main() {
    char lienzo[FILAS][COLUMNAS];
    int x = 10;
    int y = FILAS / 2;
    double rotacion = 0;
    int direccion = 1;
    
    printf(">>> BALON SOLIDO 3D <<<\n");
    printf("Presiona Ctrl+C para detener\n\n");
    sleep(1);
    
    while(1) {
        limpiar();
        
        for(int i = 0; i < FILAS; i++)
            for(int j = 0; j < COLUMNAS; j++)
                lienzo[i][j] = ' ';
        
        dibujar_suelo(lienzo);
        dibujar_balon_solido(lienzo, x, y, rotacion);
        
        printf("      POSICION: %d\n", x);
        imprimir_lienzo(lienzo);
        
        x += direccion * 2;
        rotacion += 0.25 * direccion;
        
        if(x >= COLUMNAS - 12) direccion = -1;
        else if(x <= 10) direccion = 1;
        
        usleep(70000);
    }
    
    return 0;
}