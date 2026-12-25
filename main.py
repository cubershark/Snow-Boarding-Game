
import asyncio
import pygame
from render import Render
from terrain import Terrain
from menu import Menu
pygame.init()
screen = pygame.display.set_mode((800,600))
pygame.display.set_caption("Snow Boarding Game")
clock = pygame.Clock()
async def main():
    #screen = pygame.Surface((width,height))
    running = True
    terrain = Terrain(screen)
    menu = Menu(screen)
    pygame.event.set_allowed([pygame.QUIT])
    game = Render(screen,clock)
    difficulties = [(2.5,0.2,0),(4,0.4,2),(6,0.5,6),(8,0.6,8)]
    current_difficulty = 0
    finger_touches = {}
    mobile = False
    #terrain.display(heights[0],99)qwa
    # heights = terrain.generate(*difficulty)
    # game.load_terrain(heights)
    load = False
    # difficulty = difficulties[current_difficulty]
    # heights = terrain.generate(*difficulty)
    while running:
        mouse_down = False
        finger_release = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_down = True
            if event.type in (pygame.FINGERDOWN,pygame.FINGERMOTION):
                finger_touches[event.finger_id] = (event.x*800,event.y*600)
                mobile = True
            if event.type == pygame.FINGERUP:
                finger_release.append(finger_touches[event.finger_id])
                finger_touches.pop(event.finger_id,None)

        if not load:
            tick = clock.tick()
        load = False
        dt = tick / (1000/60)
        #print(tick / (1000/60))
        #game.tick(tick / (1000/60))
        if game.current_scene == 0:
            game.current_scene = menu.draw(mouse_down,dt,finger_touches,finger_release)
            if game.current_scene == 1:
                load = True
                difficulty = difficulties[current_difficulty]
                if game.ExtraTrees:
                    heights = terrain.generate(difficulty[0],difficulty[1],16,game.CoinRush,game.terrain_detail)
                else:
                    heights = terrain.generate(*difficulty,game.CoinRush,game.terrain_detail)
                await game.load_terrain(heights)
                #game.offset = (0,-15 * slope,-200)
                game.pitch = -4*difficulty[0]
                game.camera_offset = game.offset
        elif game.current_scene == 1:
            await game.tick(dt,mouse_down,finger_touches,mobile)
        elif game.current_scene == 2:
            game.current_scene,game.player_color,game.board_color,current_difficulty,game.render_dist,game.terrain_detail,game.ExtraTrees,game.CoinRush = menu.draw2(mouse_down,dt,finger_touches,finger_release)

        elif game.current_scene == 3:
            game.current_scene = menu.draw3(mouse_down,game.back_ground,dt,finger_touches,finger_release)
            if game.current_scene == 0:
                await game.to_menu()
            if game.current_scene == 4:
                game.current_scene = 1
                game.restart()
                difficulty = difficulties[current_difficulty]
                game.pitch = -4*difficulty[0]
        # terrain.display(heights[0],99)

        #sys.stdout.write("\033[H\033[J")
        # if tick == 1:
        #     get_data(game.screen)
        #     tick = 0
        #tick += 1
        #sys.stdout.flush()
        pygame.display.update()
        #print(clock.tick())
        await asyncio.sleep(0)
    pygame.quit()
asyncio.run(main())
