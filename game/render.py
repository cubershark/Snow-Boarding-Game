import pygame
import math
import random
from menu import Menu
import asyncio
class Render:
    def __init__(self,screen,clock):
        self.perspective = 0
        self.screen = screen
        self.m = Menu(self.screen)
        self.screenWidth,self.screenHeight = self.screen.get_size()
        self.fov = 60
        self.clock = clock
        self.d = (self.screenWidth / 2) / math.tan(math.radians(self.fov / 2))
        self.offset = (0,-100,-200)
        self.camera_offset = self.offset
        self.player = (900,-340,1500 * 12 - 200)
        if self.perspective == 0:
            self.camera = (self.player[0] + self.camera_offset[0],self.player[1] + self.camera_offset[1],self.player[2] + self.camera_offset[2])
            self.terrain_offset = 5
        else:
            self.camera = self.player
            self.terrain_offset = 30

        max_fps = 60
        self.vy = 0
        self.yaw = 180
        self.cam_yaw = 0
        self.yaw_change = 0
        self.board_dir = 0
        self.pitch = 0
        self.pitch_increase = 0
        self.pitch_change = 0
        self.new_pitch = 0
        self.vx = 0
        self.vz = 3
        self.snow_board = (self.player,0)
        self.render_dist = 6

        self.speed = 180 / max_fps
        self.rot_speed = 200 / max_fps
        self.terrain_detail = 6
        self.chunk_n = 300
        self.scene = []
        self.particles = []
        self.t = 0
        self.current_scene = 0
        self.player_color = (255,0,0)
        self.board_color = (0,0,255)
        self.accel_vy = 0
        self.last_particle = None
        self.ExtraTrees = False
        self.CoinRush = False
        self.coins = 0
        self.jump = False
        self.joy_stick = None
    def particle(self,x,y,z):
        if not self.last_particle is None:
            self.particles.append((self.last_particle,(x,y-5,z)))
        self.last_particle = (x,y,z)
    def shape(self,sides,start_dir,size):
        dir = [math.radians(start_dir + d * (360 / sides)) for d in range(sides)]
        return [(math.sin(r) * size,math.cos(r) * size) for r in dir]

    def randomTree(self):
        height = random.randint(10,20) / 10
        tree = []
        rect = []
        n = 0.6
        for z in range(2):
            points = [(x * n,y * height * 1.2,z * n) for y in range(2) for x in range(2)]
            rect.append(([points[0],points[1],points[2]],(150,100,0)))
            rect.append(([points[1],points[2],points[3]],(150,100,0)))
        for y in range(2):
            points = [(x * n,y * height * 1.2,z * n) for x in range(2) for z in range(2)]
            rect.append(([points[0],points[1],points[2]],(150,100,0)))
            rect.append(([points[1],points[2],points[3]],(150,100,0)))
        for x in range(2):
            points = [(x * n,y * height * 1.2,z * n) for y in range(2) for z in range(2)]
            rect.append(([points[0],points[1],points[2]],(150,100,0)))
            rect.append(([points[1],points[2],points[3]],(150,100,0)))
        #self.pyramid_colors = ((0,0,255),(255,0,0),(0,255,0),(255,0,0),(0,255,0))
        pyramid = []
        #n = random.randint(12,20) / 10
        pyramid = []
        #n = random.randint(12,20) / 10
        n2 = random.randint(12,18) / 10
        shape = self.shape(6,45,n2)
        positions = [(s[0] + n / 2,0,s[1] + n / 2) for s in shape]
        top = (n/2,-1.5,n/2)
        pyramid.append((positions,(0,200,0)))
        for i in range(6):
            pyramid.append(([positions[i],positions[(i + 1) % 6],top],(0,200,0)))

        tree.extend(pyramid)
        n2 *= random.randint(14,18) / 20
        y = -random.randint(16,22) / 20
        shape = self.shape(5,45,n2)
        positions = [(s[0] + n / 2,y,s[1] + n / 2) for s in shape]
        top = (n/2,-1.5 + y,n/2)
        pyramid.append((positions,(0,200,0)))
        for i in range(5):
            pyramid.append(([positions[i],positions[(i + 1) % 5],top],(0,200,0)))

        tree.extend(pyramid)

        tree.extend(rect)
        return tree,height
    async def load_terrain(self,data):
        background = self.screen.copy()
        heights = data[0]
        trees = data[1]
        coins = data[2]
        self.chunks = []
        self.tree_chunks = []
        self.coin_chunks = []
        size = self.terrain_detail
        size2 = 12
        self.terrain_heights = [[] for i in range(len(heights) * size2*size)]
        map_size = 0
        chunk = []
        tree_chunk = []
        coin_chunk = []
        next_chunk = 25
        terrain_color = (255,255,255)
        x_count = len(heights[0])
        black = self.m.dark.copy()
        d_alpha = 3*255/((len(heights) - 1 - size)/size)
        current_alpha = 0
        n = 0
        for y in range(0,len(heights)-1):
            n += 1
            row = []
            y2 = y*size
            for x in range(0,x_count-1):
                x2 = x*size
                p1 = (x2 * size2,-heights[y][x],y2 * size2)
                p2 = ((x2 + size) * size2,-heights[y][x + 1],y2 * size2)
                p3 = (x2 * size2,-heights[y + 1][x],(y2 + size) * size2)
                p4 = ((x2 + size) * size2,-heights[y + 1][x + 1],(y2 + size) * size2)
                column1 = self.lerp(p1[1],p3[1],size2*size)
                column2 = self.lerp(p2[1],p4[1],size2*size)
                for i in range(size2*size):
                    # for j in range(size):
                    #     self.terrain_heights[y * size2 + i].append(-heights[y + i][x + j][0])
                    #print(y,y*size2*size)
                    #print(len(self.lerp(column1[i],column2[i],size2)),y * size2 + i)
                    self.terrain_heights[y2 * size2 + i] += self.lerp(column1[i],column2[i],size2*size)
                row.append(max([-p1[1],-p2[1],-p3[1],-p4[1]]))
                chunk.append(([p1,p4,p2],terrain_color))
                chunk.append(([p1,p4,p3],terrain_color))
            #self.heights.append(row)

            if y2 >= next_chunk-size*2-1:
                self.chunks.append(chunk)
                self.tree_chunks.append(tree_chunk)
                self.coin_chunks.append(coin_chunk)
                chunk = []
                tree_chunk = []
                next_chunk += 25
            map_size += size2 * size
            if n == 3:
                black.set_alpha(current_alpha)
                self.screen.blit(background)
                self.screen.blit(black)
                current_alpha += d_alpha
                n = 0

                pygame.display.flip()
                await asyncio.sleep(0)

        for tree in trees:
            tree_size = random.randint(40,60)
            random_tree = self.randomTree()
            #print(tree[0]*size2,tree[1]*size2,len(self.terrain_heights),len(self.terrain_heights[tree[1]*size2]))
            try:
                self.chunks[math.floor(tree[1]*size2/self.chunk_n)].extend(self.transformShape(random_tree[0],tree[0] * size2,self.terrain_heights[round(tree[1]*size2)][round(tree[0]*size2)] - random_tree[1] * tree_size,tree[1] * size2,tree_size))
                self.tree_chunks[math.floor(tree[1]*size2/self.chunk_n)].append((tree[0]*size2,tree[1]*size2,tree_size * 0.8,tree_size * 0.8))
            except:
                pass
        coin_ids = {i:len(self.chunks[i]) for i in range(60)}
        for coin in coins:
            #print(coin[0]*size2,len(self.terrain_heights[coin[1]*size2]))
            try:
                new_pos = (coin[0]*size2,self.terrain_heights[round(coin[1]*size2)][round(coin[0]*size2)]-15,coin[1]*size2)
                chunk_n = math.floor(coin[1]*size2/self.chunk_n)
                self.chunks[chunk_n].extend([[(new_pos,(-3,(chunk_n,coin_ids[chunk_n]))),(new_pos,(-3,0))]])
                coin_ids[chunk_n] += 1
                self.coin_chunks[chunk_n].append(coin)
            except:
                pass
    def collide(self,x,y):
        for t in self.tree_chunks[math.floor(y/self.chunk_n)]:
            if t[0] <= x <= t[0] + t[2]:
                if t[1] <= y <= t[1] + t[3]:
                    return True
        return False
    def sort_points(self,points):
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)

        return sorted(points, key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    def move(self,dir,speed):
        old_player = self.player
        self.player = (self.player[0] + speed * math.sin(dir),self.player[1],self.player[2] + speed * math.cos(dir))
        try:
            if self.player[1] >= self.terrain_heights[round(self.player[2])][round(self.player[0])] - self.terrain_offset:
                self.vy = 0
                self.player = (self.player[0],self.terrain_heights[round(self.player[2])][round(self.player[0])] - self.terrain_offset,self.player[2])
        except IndexError:
            self.to_menu()
            return
        if self.vy == 0:
            if self.player[1] <= self.terrain_heights[round(self.player[2])][round(self.player[0])] - self.terrain_offset:
                self.vy = 0
                self.player = (self.player[0],self.terrain_heights[round(self.player[2])][round(self.player[0])] - self.terrain_offset,self.player[2])
        distance = self.dist(old_player,self.player)
        x = self.player[0] - old_player[0]
        y = self.player[1] - old_player[1]
        z = self.player[2] - old_player[2]
        if distance == 0:
            return
        dx = x / distance
        dy = y / distance
        dz = z / distance
        if distance > abs(speed):
            self.camera = (old_player[0] + dx * abs(speed),old_player[1] + dy * abs(speed),old_player[2] + dz * abs(speed))
        #self.pitch_change = math.degrees(math.atan2(dy,math.hypot(dx,dz)))
        if self.perspective == 0:
            self.camera = (self.player[0] + self.camera_offset[0],self.player[1] + self.camera_offset[1],self.player[2] + self.camera_offset[2])
        else:
            self.camera = self.player
    def lerp(self,a,b,change):
        d = b - a
        d/=change
        return [a + d * i for i in range(change)]
    def trig(self,dir):
        rad = math.radians(dir)
        return math.sin(rad),math.cos(rad)
    async def tick(self,dt,mouse_down,finger_touches,mobile):

        rad = math.radians(self.board_dir)

        self.yaw_trig = self.trig(self.yaw)
        self.pitch_trig = self.trig(self.pitch)
        if self.perspective == 0:
            self.camera = (self.player[0] + self.camera_offset[0],self.player[1] + self.camera_offset[1],self.player[2] + self.camera_offset[2])
        else:
            self.camera = self.player
        z = self.camera[2]+10
        if z > (len(self.chunks)-1)*self.chunk_n:
            z = (len(self.chunks)-1)*self.chunk_n

        to_render = []
        for i in range(self.render_dist):
            if math.floor(z/self.chunk_n)-i < 0:
                break
            to_render.append(self.chunks[math.floor(z/self.chunk_n)-i])
        await self.render(to_render,dt,mouse_down,finger_touches,mobile)

        ground = self.player[1] >= self.terrain_heights[round(self.player[2])][round(self.player[0])]- self.terrain_offset
        ground2 = self.player[1] >= self.terrain_heights[round(self.player[2])][round(self.player[0])] - self.terrain_offset-10
        self.vy += 0.3 * dt
        self.player = (self.player[0],self.player[1] + self.vy*dt,self.player[2])
        if ground:
            self.vy = 0
            self.player = (self.player[0],self.terrain_heights[round(self.player[2])][round(self.player[0])] - self.terrain_offset,self.player[2])

        keys = pygame.key.get_pressed()
        rad1 = math.radians(self.yaw)
        rad2 = math.radians(self.yaw - 90)
        if (keys[pygame.K_SPACE] or self.jump) and ground:
            self.vy -= 4 * math.hypot(self.snow_board[0][0]-self.player[0],self.snow_board[0][2]-self.player[2])/40


        if keys[pygame.K_a]:
            self.board_dir -= 0.6*dt
        if keys[pygame.K_d]:
            self.board_dir += 0.6*dt
        if keys[pygame.K_LEFT]:
            self.board_dir -= 0.6*dt
        if keys[pygame.K_RIGHT]:
            self.board_dir += 0.6*dt
        if not self.joy_stick is None:
            if self.joy_stick[0] < 100:
                self.board_dir -= 0.6*dt
            else:
                self.board_dir += 0.6*dt
        self.yaw = self.yaw_change + 180 + self.cam_yaw
        self.yaw_change += dt*(self.board_dir-self.yaw_change)/30
        self.move(math.radians(0),(-self.vz - math.cos(rad) * self.vx)*dt)
        self.move(math.radians(90),(-self.vx - math.sin(rad) * self.vz)*dt)

        if ground2:
            self.vx += 6/10000 * self.snow_board[1] * math.sin(rad)*dt
            self.vz += 6/10000 * self.snow_board[1] * math.cos(rad)*dt
            self.vz -= dt*(1.2 - abs(math.cos(rad) + 0.2)) * self.vz/100
            self.vx -= dt*(1.2 - abs(math.sin(rad) + 0.2)) * self.vx/100
        if self.snow_board[1] < 0 and ground2:
            self.accel_vy += self.snow_board[1]/80 * (self.vz*abs(math.cos(rad)) + self.vx*abs(math.sin(rad)))
        else:
            self.vy -= math.sqrt(abs(self.accel_vy))
            self.player = (self.player[0],self.player[1] + self.accel_vy/2,self.player[2])
            self.accel_vy = 0

        if self.vx > 7:
            self.vx = 7
        if self.vz > 7:
            self.vz = 7
        if self.player[0] <= 0:
            self.board_dir = -self.board_dir
            self.vx *= -0.8
            self.player = (10,self.player[1],self.player[2])

        if self.player[0] >= 1678:
            self.board_dir = -self.board_dir
            self.vx *= -0.8
            self.player = (1668,self.player[1],self.player[2])
        if self.player[2] >=17950:
            self.vz = 3
        if self.collide(self.snow_board[0][0],self.snow_board[0][2]):
            self.vx *= -0.8
            self.vz *= -0.8
        if self.perspective == 0:

            offset = self.rotate(self.offset[0],self.offset[2],(0,0),self.trig(-self.yaw))
            self.camera_offset = (offset[0],self.offset[1],offset[1])
            dist = math.hypot(self.camera_offset[0],self.camera_offset[2])
            dx = self.camera_offset[0]/dist
            dz = self.camera_offset[2]/dist
            offset = self.rotate(dist,self.camera_offset[1],(0,0),self.pitch_trig)
            self.camera_offset = (dx*offset[0],offset[1],dz*offset[0])
        self.t += dt
        if self.t >= 3:
            if ground2:
                self.particle(self.player[0],self.player[1] + 10,self.player[2])
            else:
                self.last_particle = (self.player[0],self.player[1] + 10,self.player[2])
            self.t = 0
        pygame.draw.rect(self.screen,(0,0,0),self.m.scaleRect(20,50,15,350),border_radius=15)
        pygame.draw.rect(self.screen,(200,200,200),self.m.scaleRect(21,51,12,347),border_radius=15)
        pygame.draw.polygon(self.screen,self.player_color,self.m.scale([(17,60 + (self.player[2]/17000*350)),(27,40 + (self.player[2]/17000*350)),(38,60 + (self.player[2]/17000*350)),((27,55 + (self.player[2]/17000*350)))]))
        if self.current_scene == 3:
            self.back_ground = self.screen.copy()
    def rotate_point(self,point):
        rotated = self.rotate(point[0],point[2],(self.camera[0],self.camera[2]),self.yaw_trig)
        new_point = (rotated[0],point[1],rotated[1])
        rotated = self.rotate(new_point[2],new_point[1],(self.camera[2],self.camera[1]),self.pitch_trig)
        new_point = (new_point[0],rotated[1],rotated[0])
        return new_point
    def circle(self,point,radius,color,coin=False):
        new_point = self.rotate_point(point)

        if new_point[2] <= self.camera[2]:
            return


        new_point = self.convert(*new_point)
        if coin:
            dist = abs(point[2] - self.camera[2])//5
            y = 255-dist
            if y < 0:
                y = 0
            g = 170-dist
            if g < 0:
                g = 0
            pygame.draw.circle(self.screen,(y,y,0),new_point,radius)
            pygame.draw.rect(self.screen,(y,g,0),(new_point[0]-radius/4,new_point[1]-radius*0.75,radius/2,radius*1.5))
        else:
            pygame.draw.circle(self.screen,color,new_point,radius)

    def line(self,points,color,thickness):
        new_points = [self.rotate_point(p) for p in points]

        for t in new_points:
            if t[2] <= self.camera[2]:
                new_points = self.clip(new_points,self.camera[2])
                if new_points is None:
                    return
                else:
                    break
        new_points = [self.convert(*p) for p in new_points]
        outside = [p[0] for p in new_points if p[0] < -150]
        outside2 = [p[0] for p in new_points if p[0] > self.screenWidth + 150]
        outside3 = [p[1] for p in new_points if p[1] < -200]
        outside4 = [p[1] for p in new_points if p[1] > self.screenHeight + 200]
        if len(outside) < len(points) and len(outside2) < len(points) and len(outside3) < len(points) and len(outside4) < len(points):
            pygame.draw.line(self.screen,color,new_points[0],new_points[1],thickness)
    def polygon(self,points,color):
        #dist = math.hypot(points[0][0] - self.camera[0],points[0][2] - self.camera[2]) / 5
        dist = abs(points[0][2] - self.camera[2])//5
        new_color = tuple([0 if c - dist < 0 else 255 if c - dist > 255 else c - dist for c in color])
        new_points = [self.rotate_point(p) for p in points]


        for t in new_points:
            if t[2] <= self.camera[2]:
                new_points = self.clip(new_points,self.camera[2])
                if new_points is None:
                    return
                else:
                    break
        new_points = [self.convert(*p) for p in new_points]
        outside = [p[0] for p in new_points if p[0] < -300]
        outside2 = [p[0] for p in new_points if p[0] > self.screenWidth + 300]
        outside3 = [p[1] for p in new_points if p[1] < -300]
        outside4 = [p[1] for p in new_points if p[1] > self.screenHeight + 300]
        #if len(outside) < 0 and len(outside2) == 0 and len(outside3) == 0 and len(outside4) == 0:
        if len(outside) < len(points) and len(outside2) < len(points) and len(outside3) < len(points) and len(outside4) < len(points):
            pygame.draw.polygon(self.screen,new_color,new_points)

    def dot(self,v1,v2):
        return v1[0] * v2[0] + v1[1] * v2[1]
    def cross(self,v1,v2):
        x = v1[1] * v2[2] - v1[2] * v2[1]
        y = v1[0] * v2[2] - v1[2] * v2[0]
        z = v1[0] * v2[1] - v1[1] * v2[0]
        return (x,y,z)
    def normal(self,triangle):
        p1 = triangle[0]
        p2 = triangle[1]
        p3 = triangle[2]
        v1 = (p2[0] - p1[0],p2[1] - p1[1])
        v2 = (p3[0] - p1[0],p3[1] - p1[1])

    def convert(self,x,y,z):
        return (x - self.camera[0]) / (z - self.camera[2]) * self.d + self.screenWidth / 2,(y - self.camera[1]) / (z - self.camera[2]) * self.d
    def rotate(self,x,y,target,matrix):
        new_x = x - target[0]
        new_y = y - target[1]
        final_x = new_x * matrix[1] - new_y * matrix[0]
        final_y = new_x * matrix[0] + new_y * matrix[1]
        return final_x + target[0],final_y + target[1]
    def transformShape(self,sides,x,y,z,scale):
        new_sides = [(self.transform(s[0],x,y,z,scale),s[1]) for s in sides]
        return new_sides
    def rotateShape(self,sides,yaw,pitch,roll):
        shape = []
        total_points = []
        for s in sides:
            total_points.extend(s[0])
        center = self.average(total_points)
        for data in sides:
            points = data[0]
            rotated = [self.rotate(p[0],p[2],center,self.trig(yaw)) for p in points]
            new_points = [(rotated[i][0],points[i][1],rotated[i][1]) for i in range(len(rotated))]

            rotated = [self.rotate(p[2],p[1],center,self.trig(pitch)) for p in new_points]
            new_points = [(new_points[i][0],rotated[i][1],rotated[i][0]) for i in range(len(rotated))]

            rotated = [self.rotate(p[0],p[1],center,self.trig(roll)) for p in new_points]
            new_points = [(rotated[i][0],rotated[i][1],new_points[i][2]) for i in range(len(rotated))]
            shape.append((new_points,data[1]))
        shape = self.set_pos(shape,*center)
        return shape
    def transform(self,points,x,y,z,scale):
        new_points = [(p[0] * scale + x,p[1] * scale + y,p[2] * scale + z) for p in points]
        return new_points
    def set_pos(self,shape,x,y,z):
        total_points = []
        for s in shape:
            total_points.extend(s[0])
        center = self.average(total_points)
        new_points = self.transformShape(shape,x - center[0],y - center[1],z - center[2],1)
        return new_points
    def dist(self,point1,point2):
        x = point1[0] - point2[0]
        y = point1[1] - point2[1]
        z = point1[2] - point2[2]
        return math.sqrt(x ** 2 + y ** 2 + z ** 2)
    def average(self,points):
        x = sum([p[0] for p in points]) / len(points)
        y = sum([p[1] for p in points]) / len(points)
        z = sum([p[2] for p in points]) / len(points)
        return x,y,z
    def clip(self,triangle,z):
        #return None
        p1 = triangle.copy()
        p2 = []
        for p in triangle:
            if p[2] <= z:
                p1.remove(p)
                p2.append(p)


        if len(p1) > 0:
            #return None
            new_points = [*p1]
            for start_p in p1:
                for end_p in p2:
                    x_change = end_p[0] - start_p[0]
                    y_change = end_p[1] - start_p[1]
                    z_change = end_p[2] - start_p[2]
                    if z_change == 0:
                        return None
                    dx = x_change / z_change
                    dy = y_change / z_change
                    new_z_change = z - start_p[2]
                    new_points.append((start_p[0] + dx * new_z_change,start_p[1] + dy * new_z_change,z + 0.1))

            return new_points
        else:
            return None
    def restart(self):
        self.player = (900,-340,1500 * 12 - 200)
        self.vy = 0
        self.yaw = 180
        self.cam_yaw = 0
        self.yaw_change = 0
        self.board_dir = 0
        self.pitch = -15
        self.pitch_increase = 0
        self.pitch_change = 0
        self.new_pitch = 0
        self.vx = 0
        self.vz = 3
        self.board_dir = 0
        self.snow_board = (self.player,0)
        self.accel_vy = 0
        self.particles = []
        self.last_particle = None
    async def to_menu(self):
        background = self.screen.copy()
        self.current_scene = 0
        self.counter_size = 1
        self.counter_d = 0
        self.coins = 0
        self.restart()
        alpha = 0
        alpha_change = 5
        black = self.m.dark.copy()
        while alpha < 255:
            tick = self.clock.tick()
            dt = tick / (1000/60)
            black.set_alpha(alpha)
            alpha += alpha_change*dt
            self.screen.blit(background)
            self.screen.blit(black)
            pygame.display.update()
            await asyncio.sleep(0)
    async def render(self,objects,dt,mouse_down,finger_touches,mobile):
        touch_points = [*finger_touches.values()]
        height1 = 16
        height2 = 18
        arm_length = 8
        w = 8
        l = 40
        color = self.player_color
        rad = math.radians(-self.board_dir)
        sin1 = math.sin(rad)
        cos1 = math.cos(rad)
        if self.player[1] < self.terrain_heights[round(self.player[2])][round(self.player[0])]-self.terrain_offset:
            pos2 = (self.player[0] + sin1 * l,self.player[1] + self.snow_board[1],self.player[2] - cos1 * l)
            dy = -self.snow_board[1]/self.dist(self.player,pos2)
        else:
            try:
                y = self.terrain_heights[round(self.player[2] - cos1 * l)][round(self.player[0] + sin1 * l)]-self.terrain_offset
            except IndexError:
                await self.to_menu()
                return
            pos2 = (self.player[0] + sin1 * l,y,self.player[2] - cos1 * l)
            d = self.dist(self.player,pos2)
            l *= 40/d
            dy = (self.player[1]-y)/d
            pos2 = (self.player[0] + sin1 * l,self.player[1] - dy*40,self.player[2] - cos1 * l)
            self.snow_board = (pos2,pos2[1] - self.player[1])

        self.screen.fill((0,200,220))
        points = []
        #points.append((self.player[0] + (pos2[0] - self.player[0]) * 1,self.player[1] + (pos2[1] - self.player[1]) * 1-5,self.player[2] + (pos2[2] - self.player[2]) * 1))
        for i in range(0,180,36):
            rad2 = math.radians(-self.board_dir-90+i)
            points.append((pos2[0] + math.sin(rad2) * w,pos2[1]-5,pos2[2] - math.cos(rad2) * w))
        for i in range(0,180,36):
            rad2 = math.radians(-self.board_dir-90+i)
            points.append((self.player[0] - math.sin(rad2) * w,self.player[1]-5,self.player[2] + math.cos(rad2) * w))
        center = (self.player[0] + sin1 * l/2,self.player[1] - dy*40/2 - height1,self.player[2] - cos1 * l/2)
        head = (center[0],center[1]-height2,center[2])
        leg1 = (self.player[0] + sin1 * 2*l/3,self.player[1] - dy*4*40/5,self.player[2] - cos1 * 2*l/3)
        leg2 = (self.player[0] + sin1 * l/3,self.player[1] - dy*40/5,self.player[2] - cos1 * l/3)
        r = math.radians(self.board_dir + 90)
        n = 4
        knee1 = (leg1[0] - math.sin(r)*n,leg1[1]-height1/2,leg1[2] - math.cos(r)*n)
        knee2 = (leg2[0] - math.sin(r)*n,leg2[1]-height1/2,leg2[2] - math.cos(r)*n)

        arm = (center[0],center[1]-height2/3,center[2])
        r = math.radians(self.board_dir + 10)
        r2 = math.radians(self.board_dir + 170)
        arm1 = (arm[0] - math.sin(r)*arm_length,arm[1],arm[2] - math.cos(r)*arm_length)
        arm2 = (arm[0] - math.sin(r2)*arm_length,arm[1],arm[2] - math.cos(r2)*arm_length)
        r = math.radians(self.board_dir + 110)
        r2 = math.radians(self.board_dir + 70)
        arm3 = (arm1[0] - math.sin(r)*arm_length,arm1[1],arm1[2] - math.cos(r)*arm_length)
        arm4 = (arm2[0] - math.sin(r2)*arm_length,arm2[1],arm2[2] - math.cos(r2)*arm_length)
        new_objects = objects.copy()
        new_objects.append([[(head,(-2,0)),(head,(-2,0))]])
        new_objects.append([[(leg1,(-1,0,color,7)),(knee1,(-1,0))]])
        new_objects.append([[(leg2,(-1,0,color,7)),(knee2,(-1,0))]])
        new_objects.append([[(center,(-1,0,color,7)),(knee1,(-1,0))]])
        new_objects.append([[(center,(-1,0,color,7)),(knee2,(-1,0))]])
        new_objects.append([[(center,(-1,0,color,7)),(head,(-1,0))]])
        new_objects.append([[(arm,(-1,0,color,7)),(arm1,(-1,0))]])
        new_objects.append([[(arm,(-1,0,color,7)),(arm2,(-1,0))]])
        new_objects.append([[(arm1,(-1,0,color,7)),(arm3,(-1,0))]])
        new_objects.append([[(arm2,(-1,0,color,7)),(arm4,(-1,0))]])

        new_objects.append([[(self.particles[i][0],(-1,i,(180,180,180),22)),(self.particles[i][1],(-1,i))] for i in range(len(self.particles))])
        new_objects.append([(points,self.board_color)])
        new_sides = [(1 / self.dist(sides[i][0][0],self.camera),sides[i][0],sides[i][1]) for sides in new_objects for i in range(len(sides))]
        ordered = sorted(new_sides,key=lambda x:x[0])
        deleted = 0
        for s in ordered:
            if len(s[2]) == 2:
                if s[1][1][0] == -1:
                    self.line([s[1][0],s[2][0]],s[1][1][2],s[1][1][3])
                    if s[1][0][2] > self.player[2] - self.offset[2] and s[1][1][2] == (180,180,180):
                        del self.particles[s[1][1][1] - deleted]
                        deleted += 1
                elif s[1][1][0] == -2:
                    self.circle(s[1][0],12,color)
                else:
                    self.circle(s[1][0],20/(1/s[0])*self.d,(255,255,0),True)
                    if self.player[2]-10 < s[1][0][2] < self.player[2]+10:
                        if self.player[0]-20 < s[1][0][0] < self.player[0]+20:
                            if self.player[1]-20 < s[1][0][1] < self.player[1]+20:
                                del self.chunks[s[1][1][1][0]][s[1][1][1][1]]
                                self.coins += 1



            else:
                self.polygon(s[1],s[2])
        pause = pygame.draw.circle(self.screen,(150,150,150),self.m.scale1(560,45),30*self.m.screen_multiplier)
        pygame.draw.rect(self.screen,(230,230,230),self.m.scaleRect(545,30,8,30))
        pygame.draw.rect(self.screen,(230,230,230),self.m.scaleRect(567,30,8,30))
        if self.CoinRush:
            counter = self.m.font2.render("Coins:",True,(255,140,0))
            self.screen.blit(counter,self.m.scale1(10,10))
            number = self.m.font2.render(str(self.coins),True,(255,255,0))
            self.screen.blit(number,self.m.scale1(100,10))
        if mouse_down and pause.collidepoint(*pygame.mouse.get_pos()) or any([pause.collidepoint(*p) for p in touch_points]):
            self.current_scene = 3
        self.joy_stick = None
        if mobile:
            closest_touch = (None,99999)
            joy_stick = self.m.scale1(100,360)
            pygame.draw.circle(self.screen,(200,200,200),joy_stick,50)
            for p in touch_points:
                dist = math.hypot(joy_stick[0]-p[0],joy_stick[1]-p[1])
                if dist < closest_touch[1]:
                    closest_touch = (p,dist)
            if not closest_touch[0] is None:
                if closest_touch[1] > 70:
                    dx = joy_stick[0] - closest_touch[0][0]
                    dy = joy_stick[1] - closest_touch[0][1]
                    new_touch = (joy_stick[0] - dx*70/closest_touch[1],joy_stick[1] - dy*70/closest_touch[1])
                    self.joy_stick = new_touch
                    pygame.draw.circle(self.screen,(240,240,240),new_touch,25)
                else:
                    pygame.draw.circle(self.screen,(240,240,240),closest_touch[0],25)
            jump = pygame.draw.circle(self.screen,(200,200,200),self.m.scale1(500,360),50)
            pygame.draw.rect(self.screen,(240,240,240),self.m.scaleRect(492,350,15,40))
            pygame.draw.polygon(self.screen,(240,240,240),self.m.scale([(482,350),(518,350),(500,330)]))
            if any([jump.collidepoint(*p) for p in touch_points]):
                self.jump = True
            else:
                self.jump = False

