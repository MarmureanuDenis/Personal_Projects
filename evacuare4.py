import pygame
import random
import math
import numpy as np
import time

# Initializare Pygame
pygame.init()

# Dimensiuni ecran
LATIME_ECRAN = 800
INALTIME_ECRAN = 600
ecran = pygame.display.set_mode((LATIME_ECRAN, INALTIME_ECRAN))
pygame.display.set_caption("Simulare Evacuare - Chamfer")

# Culori
NEGRU = (0, 0, 0)
ALB = (255, 255, 255)
ROZ = (255, 105, 180)
VERDE = (0, 255, 0)
ALBASTRU = (0, 0, 255)

# Font pentru text
font = pygame.font.SysFont("Arial", 18)

# Clasa BlocIesire

class BlocIesire:
    def __init__(self, latime_ecran, inaltime_ecran):
        self.latura = 20
        self.culoare = ROZ
        self.text = "Iesire"

        self.x = 50
        self.y = 0

    def desenare(self, ecran):
        pygame.draw.rect(ecran, self.culoare, (self.x, self.y, self.latura, self.latura))
        eticheta = font.render(self.text, True, ALB)
        ecran.blit(eticheta, (self.x, self.y - 20))



# Clasa Agent
class Agent:
    def __init__(self, latime_ecran, inaltime_ecran, matrice_pereti):
        while True:
            x = random.randint(50, latime_ecran - 50)
            y = random.randint(50, inaltime_ecran - 50)
            if matrice_pereti[x, y] == 0:
                self.x = x
                self.y = y
                break

        self.culoare = VERDE
        self.raza = 5
        self.viteza_baza = 1 
        self.viteza_minima = 0.2  

    def calculeaza_vecini_apropiati(self, agenti, raza_proximitate):
        vecini = []
        for agent in agenti:
            if agent is not self:
                distanta = math.sqrt((self.x - agent.x) ** 2 + (self.y - agent.y) ** 2)
                if distanta < raza_proximitate:
                    vecini.append(agent)
        return vecini

    def miscare(self, matrice_distante, matrice_pereti, agenti, raza_proximitate=30):
        vecini_apropiati = self.calculeaza_vecini_apropiati(agenti, raza_proximitate)
        numar_vecini = len(vecini_apropiati)
        x, y = int(self.x), int(self.y)

        if numar_vecini == 0:
            viteza_curenta = self.viteza_baza
        else:
            distanta_agent = matrice_distante[x, y]
            cel_mai_apropiat_vecin = min(
                vecini_apropiati, key=lambda agent: matrice_distante[int(agent.x), int(agent.y)]
            )
            distanta_vecin = matrice_distante[int(cel_mai_apropiat_vecin.x), int(cel_mai_apropiat_vecin.y)]

            if distanta_agent <= distanta_vecin:
                viteza_curenta = self.viteza_baza
            else:
                factor_penalizare = max(0.0, 1 - 0.2 * numar_vecini)
                viteza_curenta = max(self.viteza_baza * factor_penalizare, self.viteza_minima)

        directii = [
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (1, 1), (-1, 1), (1, -1)
        ]

        vecini_validi = []
        for dx, dy in directii:
            nx, ny = x + dx, y + dy
            if 0 <= nx < LATIME_ECRAN and 0 <= ny < INALTIME_ECRAN:
                if matrice_pereti[nx, ny] == 0:
                    vecini_validi.append((nx, ny))

        if not vecini_validi:
            self.x += random.choice([-5, 5])
            self.y += random.choice([-5, 5])
            self.x = max(0, min(LATIME_ECRAN - 1, self.x))
            self.y = max(0, min(INALTIME_ECRAN - 1, self.y))
            return

        best_move = min(vecini_validi, key=lambda v: matrice_distante[v[0], v[1]])
        self.x += (best_move[0] - x) * viteza_curenta
        self.y += (best_move[1] - y) * viteza_curenta

    def desenare(self, ecran):
        pygame.draw.circle(ecran, self.culoare, (int(self.x), int(self.y)), self.raza)


# Clasa Perete

class Perete:
    """
    Un perete rectangular, definit prin (x, y, latime, inaltime).
    """
    def __init__(self, x, y, latime, inaltime):
        self.x = x
        self.y = y
        self.latime = latime
        self.inaltime = inaltime
        self.culoare = ALBASTRU

    def desenare(self, ecran):
        pygame.draw.rect(ecran, self.culoare, (self.x, self.y, self.latime, self.inaltime))

def generare_obstacole_random(numar_obstacole=20):
    obstacole = []
    for _ in range(numar_obstacole):
        x = random.randint(10, LATIME_ECRAN - 10)
        y = random.randint(10, INALTIME_ECRAN - 10)
        latime = random.randint(10, 15)  
        inaltime = random.randint(10, 15)
        obstacole.append(Perete(x, y, latime, inaltime))  
    return obstacole
#  Pereti 

def generare_pereti_scoala_complet():
    p = []
    grosime = 5

    # 1. Peretii exteriori
    p.append(Perete(0, 0, 800, grosime))           # sus
    p.append(Perete(0, 0, grosime, 600))           # stanga
    p.append(Perete(795, 0, grosime, 600))         # dreapta
    p.append(Perete(0, 595, 800, grosime))         # jos

# 2. Clase superior+baie / ADM
    p.append(Perete(130, 0, grosime, 150))         # segment sus
    p.append(Perete(330, 0, grosime, 150))         # Teaching Rooms
    p.append(Perete(530, 0, grosime, 150))         # Teaching Rooms
    p.append(Perete(730, 0, grosime, 150))         # Teaching Rooms
    p.append(Perete(0, 150, 80, grosime))          # segment stanga
    p.append(Perete(130, 150, 20, grosime))        # segment dreapta (ușa la x=80..130)
    p.append(Perete(180, 150, 190, grosime))       # segment dreapta
    p.append(Perete(390, 150, 160 - grosime, grosime)) # segment dreapta
    p.append(Perete(570, 150, 180 - grosime, grosime)) # segment dreapta
    p.append(Perete(770, 150, 30 - grosime, grosime))  # segment dreapta
    p.append(Perete(755, 100, 45 - grosime, grosime))  # segment dreapta

    p.append(Perete(80, 150, grosime, 50))  
    p.append(Perete(80, 220, grosime, 35))  
    p.append(Perete(0, 250, 80, grosime))

    p.append(Perete(80, 250, grosime, 78))
    p.append(Perete(80, 358, grosime, 47))
    p.append(Perete(0, 400, 80, grosime))

# 3. biblioteca
    p.append(Perete(220, 230, 135 ,grosime))
    p.append(Perete(385, 230, 135 ,grosime))
    p.append(Perete(220, 390, 135 ,grosime))
    p.append(Perete(385, 390, 140 ,grosime))

    p.append(Perete(220, 230, grosime, 60))
    p.append(Perete(220, 330, grosime, 60))
    p.append(Perete(520, 230, grosime, 60))
    p.append(Perete(520, 330, grosime, 60))


   
#mententanta 
    p.append(Perete(730, 250, 80, grosime))
    p.append(Perete(730, 350, 80, grosime))
    p.append(Perete(730, 250, grosime, 35))
    p.append(Perete(730, 315, grosime, 35))


# 4. Coridor central la y=350
    p.append(Perete(0, 450, 20, grosime))        # segment stanga
    p.append(Perete(40, 450, 55, grosime))
    p.append(Perete(115, 450, 30, grosime))        # segment stanga
    p.append(Perete(130, 450, grosime, 150))       # segment stanga
    p.append(Perete(65, 450, grosime, 150))       # segment stnga
    p.append(Perete(170, 450, 160, grosime))       # segment central
    p.append(Perete(300, 450, grosime, 150))       # segment central
    p.append(Perete(350, 450, 190, grosime))       # segment dreapta
    p.append(Perete(530, 450, grosime, 150))       # segment central
    p.append(Perete(570, 450, 180, grosime))       # segment dreapta
    p.append(Perete(730, 450, grosime, 150))       # segment dreapta
    p.append(Perete(770, 450, 30 - grosime, grosime)) # segment dreapta
    p.append(Perete(0, 500, 45, grosime))
    p.append(Perete(85, 500, 45, grosime))      
    p.append(Perete(130, 600, 700, grosime))       # stanga

# 5. Dreapta-jos 
    p.append(Perete(755, 500, 45 - grosime, grosime)) # segment jos

    obstacole_mici = generare_obstacole_random(numar_obstacole=30)
    for obstacol in obstacole_mici:
        obstacol.culoare = (255, 0, 0)  # Rosu

    p.extend(obstacole_mici)  
    return p


# Functie Chamfer 8 directii

def calculeaza_chamfer_8(pereti, iesire):
    dist_mat = np.full((LATIME_ECRAN, INALTIME_ECRAN), math.inf, dtype=float)
    matrice_pereti = np.zeros((LATIME_ECRAN, INALTIME_ECRAN), dtype=int)

    # Marcare pereti
    for perete in pereti:
        for px in range(perete.x, perete.x + perete.latime):
            for py in range(perete.y, perete.y + perete.inaltime):
                if 0 <= px < LATIME_ECRAN and 0 <= py < INALTIME_ECRAN:
                    matrice_pereti[px, py] = 1  # perete

    # Setam distanta 0 în zona iesirii (20x20)
    for ex in range(iesire.x, iesire.x + iesire.latura):
        for ey in range(iesire.y, iesire.y + iesire.latura):
            if 0 <= ex < LATIME_ECRAN and 0 <= ey < INALTIME_ECRAN:
                dist_mat[ex, ey] = 0

    def cost(a, b, c, d):
        # orizontal/vertical => 10, diagonal => 14
        if abs(a - c) + abs(b - d) == 1:
            return 10
        else:
            return 14

    # inainte
    for y in range(INALTIME_ECRAN):
        for x in range(LATIME_ECRAN):
            if matrice_pereti[x, y] == 1:
                continue
            for (vx, vy) in [(x - 1, y), (x, y - 1), (x - 1, y - 1), (x + 1, y - 1)]:
                if 0 <= vx < LATIME_ECRAN and 0 <= vy < INALTIME_ECRAN:
                    if matrice_pereti[vx, vy] == 0:
                        dist_mat[x, y] = min(dist_mat[x, y], dist_mat[vx, vy] + cost(x, y, vx, vy))

    # inapoi
    for y in range(INALTIME_ECRAN - 1, -1, -1):
        for x in range(LATIME_ECRAN - 1, -1, -1):
            if matrice_pereti[x, y] == 1:
                continue
            for (vx, vy) in [(x + 1, y), (x, y + 1), (x + 1, y + 1), (x - 1, y + 1)]:
                if 0 <= vx < LATIME_ECRAN and 0 <= vy < INALTIME_ECRAN:
                    if matrice_pereti[vx, vy] == 0:
                        dist_mat[x, y] = min(dist_mat[x, y], dist_mat[vx, vy] + cost(x, y, vx, vy))

    dist_mat = dist_mat.astype(float) / 10.0
    return dist_mat, matrice_pereti

def main():
    NUMAR_AGENTI = 50


    def initialize_game():

        pereti = generare_pereti_scoala_complet()

        
        bloc_iesire = BlocIesire(LATIME_ECRAN, INALTIME_ECRAN)

        
        matrice_distante, matrice_pereti = calculeaza_chamfer_8(pereti, bloc_iesire)

      
        agenti = [
            Agent(LATIME_ECRAN, INALTIME_ECRAN, matrice_pereti)
            for _ in range(NUMAR_AGENTI)
        ]

        return pereti, bloc_iesire, matrice_distante, matrice_pereti, agenti

   
    pereti, bloc_iesire, matrice_distante, matrice_pereti, agenti = initialize_game()

    clock = pygame.time.Clock()
    running = True
    pauza = False  

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    pauza = not pauza  

               
                if event.key == pygame.K_r:
                    pereti, bloc_iesire, matrice_distante, matrice_pereti, agenti = initialize_game()
                    pauza = False  

            
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                print(x, y)

        if not pauza: 
            ecran.fill(NEGRU)

          
            bloc_iesire.desenare(ecran)

           
            for p in pereti:
                p.desenare(ecran)

           
            for agent in agenti:
                agent.miscare(matrice_distante, matrice_pereti, agenti)
                agent.desenare(ecran)

            raza_proximitate = 25
            for agent in agenti:
                pygame.draw.circle(ecran, (255, 0, 0), (int(agent.x), int(agent.y)), raza_proximitate, 1)
            pygame.display.flip()

        clock.tick(120)

    pygame.quit()


if __name__ == "__main__":
    main()
