import random
import pygame
import math
class Terrain:
    def __init__(self,screen):
        self.screen = screen
        self.screen_width,self.screen_height = screen.get_size()
        self.size = 100

    def create_gradients(self,width,height):
        self.gradients = []
        for y in range(int(height)):
            row = []
            for x in range(int(width)):
                row.append(self.randomVector())
            self.gradients.append(row)
    def randomVector(self):
        return (random.randint(-100,100) / 100,random.randint(-100,100) / 100)
    def lerp(self,a,b,t):
        return a + t * (b - a)
    def fade(self,t):
        #return (t)
        return (t ** 5) * 6 - (t ** 4) * 15 + (t ** 3) * 10
    def dot(self,v1,v2):
        return v1[0] * v2[0] + v1[1] * v2[1]
    def noise(self,x,y):
        x0 = math.floor(x)
        y0 = math.floor(y)
        u = x - x0
        v = y - y0
        sx = self.fade(u)
        sy = self.fade(v)
        TopLeft = (x0,y0)
        TopRight = (x0 + 1,y0)
        BottomLeft = (x0,y0 + 1)
        BottomRight = (x0 + 1,y0 + 1)
        g1 = self.gradients[TopLeft[1]][TopLeft[0]]
        g2 = self.gradients[TopRight[1]][TopLeft[0]]
        g3 = self.gradients[BottomLeft[1]][TopLeft[0]]
        g4 = self.gradients[BottomRight[1]][TopLeft[0]]
        v1 = (x - TopLeft[0],y - TopLeft[1])
        v2 = (x - TopRight[0],y - TopRight[1])
        v3 = (x - BottomLeft[0],y - BottomLeft[1])
        v4 = (x - BottomRight[0],y - BottomRight[1])
        n1 = self.dot(g1,v1)
        n2 = self.dot(g2,v2)
        n3 = self.dot(g3,v3)
        n4 = self.dot(g4,v4)
        return self.lerp(self.lerp(n1,n2,sx),self.lerp(n3,n4,sx),sy)
        #return n1 + n2 + n3 + n4
    def pixel(self,x,y):
        numbers = [(30,1),(15,0.5),(7.5,0.25),(3.75,0.125)]
        #numbers = [(1,1)]
        value = 0
        for n in numbers:
            value += self.noise(x * (1 / n[0]),y * (1 / n[0])) * n[1]
        #print(value * 255)
        return value * 255



    def generate(self,slope,bumpiness,tree,CoinRush,detail):
        heights = []
        trees = []
        coins = []
        self.create_gradients(151//3.75,1510//3.75)
        for y in range(0,1500,detail):
            row = []
            for x in range(0,150,detail):
                #print(y / (200 / self.size))
                value = y * slope + self.pixel(x / (100 / self.size),y / (100 / self.size))*bumpiness
                row.append(value)

            heights.append(row)

        for y in range(0,1500):
            for x in range(0,150):
                if x < 147 and not (x==75 and y>1400):
                    if random.randint(1,10000) <= tree:
                        trees.append((x,y))
                    if CoinRush:
                        if random.randint(1,10000) <= 6:
                            coins.append((x,y))

        return heights,trees,coins
                #print(value)
                #pygame.draw.rect(self.screen,(value,value,value),(x * 5,y * 5,5,5))
    # def generate(self,length,change):
    #     heights = []
    #     h = 0
    #     h_change = 1
    #     last_change = 1
    #     for i in range(length):
    #         heights.append(h)
    #         h_change = random.randint(-change,change)
    #         h += h_change + last_change / 2
    #         last_change = h_change + last_change / 2
    #     return heights
    def display(self,data,count):
        width = self.screen_width / count
        for i in range(count):
            pygame.draw.line(self.screen,(255,0,0),(i * width,-data[i] + self.screen_height / 2),((i + 1) * width,-data[i + 1] + self.screen_height / 2),3)