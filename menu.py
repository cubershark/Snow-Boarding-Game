import pygame
import math
class Menu:
    def __init__(self,screen):
        self.screen = screen
        self.width,self.height = screen.get_size()
        self.background = pygame.Surface((self.width,self.height))
        self.background.fill((0,200,220))
        self.screen_multiplier = 4/3
        pygame.draw.polygon(self.background,(255,255,255),self.scale([(0,100),(0,450),(600,450)]))
        pygame.draw.polygon(self.background,(255,255,255),self.scale([(0,200),(0,450),(900,450)]))
        points = []
        w = 100
        w2 = 20
        angle = 105
        rad = math.radians(angle)
        for i in range(0,180,36):
            rad2 = math.radians(angle-90+i)
            points.append((400 - math.sin(rad2) * w2,300 + math.cos(rad2) * w2))
        for i in range(0,180,36):
            rad2 = math.radians(angle-90+i)
            points.append((400 + math.sin(rad)*w + math.sin(rad2) * w2,300 - math.cos(rad)*w - math.cos(rad2) * w2))
        pygame.draw.polygon(self.background,(0,0,255),self.scale(points))
        pygame.draw.line(self.background,(255,0,0),*self.scale([(420,300),(440,260)]),11)
        pygame.draw.line(self.background,(255,0,0),*self.scale([(470,310),(440,260)]),11)
        pygame.draw.line(self.background,(255,0,0),*self.scale([(440,210),(440,260)]),11)
        pygame.draw.circle(self.background,(255,0,0),self.scale1(440,210),20)
        pygame.draw.line(self.background,(255,0,0),*self.scale([(440,245),(410,230)]),11)
        pygame.draw.line(self.background,(255,0,0),*self.scale([(440,245),(470,230)]),11)
        #pygame.draw.rect(self.background,(200,200,200),(0,0,170,450))
        self.n = 1
        self.w = 150
        self.h = 60
        self.w2 = 150
        self.h2 = 60
        self.target_n = 1
        self.n2 = 1
        self.target_n2 = 1
        self.n3 = 1
        self.target_n3 = 1
        self.player_color = (255,0,0)
        self.board_color = (0,0,255)
        self.color_index = 0
        self.board_color_index = 8
        self.difficulty_index = 0
        self.difficulty_icons = [pygame.Surface(self.scale1(44,44),pygame.SRCALPHA) for i in range(4)]
        pygame.draw.circle(self.difficulty_icons[0],(0,0,0),self.scale1(22,22),22*self.screen_multiplier)
        pygame.draw.circle(self.difficulty_icons[0],(0,200,0),self.scale1(22,22),20*self.screen_multiplier)
        pygame.draw.rect(self.difficulty_icons[1],(0,0,0),self.scaleRect(0,0,44,44))
        pygame.draw.rect(self.difficulty_icons[1],(0,128,255),self.scaleRect(1,1,42,42))
        pygame.draw.polygon(self.difficulty_icons[2],(0,0,0),self.scale([(11,22),(22,0),(33,22),(22,44)]))
        pygame.draw.polygon(self.difficulty_icons[3],(0,0,0),self.scale([(0,22),(11,0),(22,22),(11,44)]))
        pygame.draw.polygon(self.difficulty_icons[3],(0,0,0),self.scale([(22,22),(33,0),(44,22),(33,44)]))
        self.colors = [(255,0,0),(255,128,0),(255,255,0),(128,255,0),(0,255,0),(0,255,128),(0,255,255),(0,128,255),(0,0,255),(128,0,255),(255,0,255),(255,0,128)]
        self.font = pygame.font.SysFont("Arial",33)
        self.font2 = pygame.font.SysFont("Arial",38,bold=True)
        self.dark = pygame.Surface((self.width,self.height))
        self.dark.fill((0,0,0))
        self.dark.set_alpha(128)
        self.render_distance = 6
        self.graphics = 1
        self.terrain_details = [10,7,4]
        self.graphic_names = ["Low","Medium","High"]
        self.ExtraTrees = 0
        self.ExtraTreesTarget = False
        self.CoinRush = 0
        self.CoinRushTarget = False
    def scale1(self,x,y):
        return self.scale([(x,y)])[0]
    def scale(self,points):
        return [(400 + (x-300) * self.screen_multiplier,300 + (y-225) * self.screen_multiplier) for x,y in points]
    def scaleRect(self,x,y,width,height):
        return (*self.scale1(x,y),width*self.screen_multiplier,height*self.screen_multiplier)

    def draw(self,mouse_down,dt,finger_touches,finger_release):
        points = [pygame.mouse.get_pos(),*finger_touches.values()]
        clicked = 0
        self.screen.blit(self.background)

        pygame.draw.rect(self.screen,(0,int(200*self.n),0),self.scaleRect(140-self.w/2*self.n-5,375-self.h/2*self.n-5,self.w*self.n+10,self.h*self.n+10),border_radius=8)
        play = pygame.draw.rect(self.screen,(0,int(220*self.n),0),self.scaleRect(140-self.w/2*self.n,375-self.h/2*self.n,self.w*self.n,self.h*self.n),border_radius=8)
        if any([play.collidepoint(*p) for p in points]):
            self.target_n = 1.15
        else:
            self.target_n = 1
        if mouse_down and play.collidepoint(points[0]) or any([play.collidepoint(*p) for p in finger_release]):
            clicked = 1
            self.target_n = 1
            self.n = 1

        font = pygame.font.SysFont("Arial",int(40*self.target_n*self.screen_multiplier))
        text = font.render("Play",True,(255,255,255))
        text_rect = text.get_rect(center=self.scale1(160,375))
        self.screen.blit(text,text_rect)
        self.n += (self.target_n - self.n)/5*dt
        pygame.draw.polygon(self.screen,(255,255,255),self.scale([(110,375),(110 - 20*self.n,375-15*self.n),(110-20*self.n,375+15*self.n)]))

        pygame.draw.rect(self.screen,(0,int(200*self.n2),0),self.scaleRect(350-self.w2/2*self.n2-5,375-self.h2/2*self.n2-5,self.w2*self.n2+10,self.h2*self.n2+10),border_radius=8)
        customize = pygame.draw.rect(self.screen,(0,int(220*self.n2),0),self.scaleRect(350-self.w2/2*self.n2,375-self.h2/2*self.n2,self.w2*self.n2,self.h2*self.n2),border_radius=8)
        if any([customize.collidepoint(*p) for p in points]):
            self.target_n2 = 1.15
        else:
            self.target_n2 = 1
        if mouse_down and customize.collidepoint(points[0]) or any([customize.collidepoint(*p) for p in finger_release]):
            clicked = 2
            self.target_n2 = 1
            self.n2 = 1
        font = pygame.font.SysFont("Arial",int(40*self.n2))
        text = font.render("Customize",True,(255,255,255))
        text_rect = text.get_rect(center=self.scale1(350,375))
        self.screen.blit(text,text_rect)
        self.n2 += (self.target_n2 - self.n2)/5*dt
        return clicked
    def draw2(self,mouse_down,dt,finger_touches,finger_release):
        touch = finger_touches.values()
        points = [pygame.mouse.get_pos(),*touch]
        self.screen.fill((200,200,200))
        clicked = 2
        pygame.draw.rect(self.screen,(0,int(200*self.n),0),self.scaleRect(100-self.w/2*self.n-5,50-self.h/2*self.n-5,self.w*self.n+10,self.h*self.n+10),border_radius=8)
        Back = pygame.draw.rect(self.screen,(0,int(220*self.n),0),self.scaleRect(100-self.w/2*self.n,50-self.h/2*self.n,self.w*self.n,self.h*self.n),border_radius=8)
        if any([Back.collidepoint(*p) for p in points]):
            self.target_n = 1.15
        else:
            self.target_n = 1
        if mouse_down and Back.collidepoint(points[0]) or any([Back.collidepoint(*p) for p in finger_release]):
            clicked = 0
            self.target_n = 1
            self.n = 1
        font = pygame.font.SysFont("Arial",int(40*self.n))
        text = font.render("Back",True,(255,255,255))
        text_rect = text.get_rect(center=self.scale1(130,50))
        self.screen.blit(text,text_rect)
        pygame.draw.rect(self.screen,(255,255,255),self.scaleRect(50,42,35,16))
        pygame.draw.polygon(self.screen,(255,255,255),self.scale([(30,50),(50,30),(50,70)]))
        self.n += (self.target_n - self.n)/5*dt
        text = self.font.render(f"Player Color:",True,(0,0,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(100,110)))
        #pygame.draw.rect(self.screen,(150,150,150),(200,90,50,50),border_radius=15)
        pygame.draw.circle(self.screen,(0,0,0),self.scale1(215,110),22*self.screen_multiplier)
        pygame.draw.circle(self.screen,self.player_color,self.scale1(215,110),19*self.screen_multiplier)
        left = pygame.draw.polygon(self.screen,(150,150,150),self.scale([(175,110),(190,90),(190,130)]))
        right = pygame.draw.polygon(self.screen,(150,150,150),self.scale([(255,110),(240,90),(240,130)]))
        if mouse_down:
            if any([left.collidepoint(*p) for p in points]):
                self.player_color = self.colors[(self.color_index - 1)%len(self.colors)]
                self.color_index -= 1
            if right.collidepoint(*pygame.mouse.get_pos()):
                self.player_color = self.colors[(self.color_index + 1)%len(self.colors)]
                self.color_index += 1
        text = self.font.render(f"Board Color:",True,(0,0,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(100,160)))
        #pygame.draw.rect(self.screen,(150,150,150),(200,200,50,50),border_radius=15)
        pygame.draw.circle(self.screen,(0,0,0),self.scale1(215,160),22*self.screen_multiplier)
        pygame.draw.circle(self.screen,self.board_color,self.scale1(215,160),19*self.screen_multiplier)
        left = pygame.draw.polygon(self.screen,(150,150,150),self.scale([(175,160),(190,140),(190,180)]))
        right = pygame.draw.polygon(self.screen,(150,150,150),self.scale([(255,160),(240,140),(240,180)]))
        if mouse_down:
            if left.collidepoint(*pygame.mouse.get_pos()):
                self.board_color = self.colors[(self.board_color_index - 1)%len(self.colors)]
                self.board_color_index -= 1
            if right.collidepoint(*pygame.mouse.get_pos()):
                self.board_color = self.colors[(self.board_color_index + 1)%len(self.colors)]
                self.board_color_index += 1
        text = self.font.render(f"Trail Difficulty:",True,(0,0,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(100,210)))
        # pygame.draw.circle(self.screen,(0,0,0),(215,110),22)
        # pygame.draw.circle(self.screen,self.player_color,(215,110),19)
        left = pygame.draw.polygon(self.screen,(150,150,150),self.scale([(185,210),(200,190),(200,230)]))
        right = pygame.draw.polygon(self.screen,(150,150,150),self.scale([(265,210),(250,190),(250,230)]))
        icon = self.difficulty_icons[self.difficulty_index]
        self.screen.blit(icon,icon.get_rect(center=self.scale1(225,210)))
        if mouse_down:
            if left.collidepoint(*pygame.mouse.get_pos()):
                self.difficulty_index = (self.difficulty_index - 1)%len(self.difficulty_icons)
            if right.collidepoint(*pygame.mouse.get_pos()):
                self.difficulty_index = (self.difficulty_index + 1)%len(self.difficulty_icons)
        text = self.font.render(f"Render Distance:{self.render_distance}",True,(0,0,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(380,110)))
        bar = pygame.draw.rect(self.screen,(150,150,150),self.scaleRect(380-80,140-8,160,16),border_radius=15)
        pygame.draw.circle(self.screen,(240,240,240),self.scale1(300 + (self.render_distance - 3)*(160//7),140),13)
        if pygame.mouse.get_pressed()[0]:
            if bar.collidepoint(*pygame.mouse.get_pos()):
                self.render_distance = pygame.mouse.get_pos()[0]
                x = self.scale1(300,0)[0]
                y = self.scale1(460,0)[0]
                if self.render_distance < x:
                    self.render_distance = x
                if self.render_distance > y:
                    self.render_distance = y
                self.render_distance = round((self.render_distance-x)/(self.scale1(160,0)[0]/7))+3

        text = self.font.render(f"Graphics:{self.graphic_names[self.graphics]}",True,(0,0,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(380,180)))
        bar = pygame.draw.rect(self.screen,(150,150,150),self.scaleRect(380-50,210-8,100,16),border_radius=11)
        pygame.draw.circle(self.screen,(240,240,240),self.scale1(330 + self.graphics*50,210),13)
        if pygame.mouse.get_pressed()[0]:
            if bar.collidepoint(*pygame.mouse.get_pos()):
                self.graphics = pygame.mouse.get_pos()[0]
                x = self.scale1(330,0)[0]
                y = self.scale1(430,0)[0]
                if self.graphics < x:
                    self.graphics = x
                if self.graphics > y:
                    self.graphics = y
                self.graphics = round((self.graphics-x)/(self.scale1(100,0)[0]/2))

        text = self.font2.render(f"Game Modes:",True,(255,0,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(120,260)))
        text = self.font.render(f"Extra Trees:",True,(0,200,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(110,300)))
        if self.ExtraTreesTarget:
            color = (0,255,0)
        else:
            color = (255,0,0)
        bar = pygame.draw.rect(self.screen,color,self.scaleRect(180,285,60,30),border_radius=30)
        pygame.draw.circle(self.screen,(240,240,240),self.scale1(195+30*self.ExtraTrees,300),18)
        if mouse_down:
            if bar.collidepoint(*pygame.mouse.get_pos()):
                self.ExtraTreesTarget = not self.ExtraTreesTarget
        self.ExtraTrees += (self.ExtraTreesTarget - self.ExtraTrees) / 5 * dt

        text = self.font.render(f"Coin Rush:",True,(255,255,0))
        self.screen.blit(text,text.get_rect(center=self.scale1(110,340)))
        if self.CoinRushTarget:
            color = (0,255,0)
        else:
            color = (255,0,0)
        bar = pygame.draw.rect(self.screen,color,self.scaleRect(180,325,60,30),border_radius=30)
        pygame.draw.circle(self.screen,(240,240,240),self.scale1(195+30*self.CoinRush,340),18)
        if mouse_down:
            if bar.collidepoint(*pygame.mouse.get_pos()):
                self.CoinRushTarget = not self.CoinRushTarget
        self.CoinRush += (self.CoinRushTarget - self.CoinRush) / 5 * dt
        return clicked,self.player_color,self.board_color,self.difficulty_index,self.render_distance,self.terrain_details[self.graphics],self.ExtraTreesTarget,self.CoinRushTarget
    def draw3(self,mouse_down,background,dt,finger_touches,finger_release):
        points = [pygame.mouse.get_pos(),*finger_touches.values()]
        clicked = 3
        self.screen.fill((0,0,0))
        self.screen.blit(background)
        self.screen.blit(self.dark)
        pygame.draw.rect(self.screen,(200,200,200),self.scaleRect(180,50,240,350),border_radius=20)
        resume = pygame.draw.rect(self.screen,(0,int(150*self.n),200),self.scaleRect(300-80*self.n,150-25*self.n,160*self.n,50*self.n),border_radius=10)
        if any([resume.collidepoint(*p) for p in points]):
            self.target_n = 1.15
        else:
            self.target_n = 1
        if mouse_down and resume.collidepoint(points[0]) or any([resume.collidepoint(*p) for p in finger_release]):
            clicked = 1
            self.target_n = 1
            self.n = 1
        font = pygame.font.SysFont("Arial",int(35*self.n*self.screen_multiplier))
        text = font.render("Resume",True,(255,255,255))
        text_rect = text.get_rect(center=self.scale1(300,150))
        self.screen.blit(text,text_rect)
        self.n += (self.target_n - self.n)/5*dt

        toMenu = pygame.draw.rect(self.screen,(0,int(150*self.n2),200),self.scaleRect(300-80*self.n2,220-25*self.n2,160*self.n2,50*self.n2),border_radius=10)
        if any([toMenu.collidepoint(*p) for p in points]):
            self.target_n2 = 1.15
        else:
            self.target_n2 = 1
        if mouse_down and toMenu.collidepoint(points[0]) or any([toMenu.collidepoint(*p) for p in finger_release]):
            clicked = 0
            self.target_n2 = 1
            self.n2 = 1
        font = pygame.font.SysFont("Arial",int(35*self.n2*self.screen_multiplier))
        text = font.render("Menu",True,(255,255,255))
        text_rect = text.get_rect(center=self.scale1(300,220))
        self.screen.blit(text,text_rect)
        self.n2 += (self.target_n2 - self.n2)/5*dt

        restart = pygame.draw.rect(self.screen,(0,int(150*self.n3),200),self.scaleRect(300-80*self.n3,290-25*self.n3,160*self.n3,50*self.n3),border_radius=10)
        if any([restart.collidepoint(*p) for p in points]):
            self.target_n3 = 1.15
        else:
            self.target_n3 = 1
        if mouse_down and restart.collidepoint(points[0]) or any([restart.collidepoint(*p) for p in finger_release]):
            clicked = 4
            self.target_n3 = 1
            self.n3 = 1
        font = pygame.font.SysFont("Arial",int(35*self.n3*self.screen_multiplier))
        text = font.render("Restart",True,(255,255,255))
        text_rect = text.get_rect(center=self.scale1(300,290))
        self.screen.blit(text,text_rect)
        self.n3 += (self.target_n3 - self.n3)/5*dt
        return clicked