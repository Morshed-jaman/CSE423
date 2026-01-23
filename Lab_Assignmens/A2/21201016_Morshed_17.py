# --------------> Catch the Diamonds!<------------

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *


import random
import time
import math

#Window & Global State

Window_Width, Window_Height = 450, 650
Game_Playing = 0
Game_Paused = 1
Game_Over = 2

Game_State = Game_Playing
CHEAT_MODE = False
SCORE = 0
# Timing
last_DTime = None

# Diamond parameters
Diamond_CX = 250.0
Diamond_CY = 430.0
Diamond_Width = 24.0
Diamond_Height = 32.0
Diamond_Color = (1.0, 0.0, 0.0)
Diamond_Base_Speed = 65.0     
diamond_Speed = Diamond_Base_Speed
Diamond_acceleration = 5.0            
diamond_Visiblity = True


# Catcher parameters
Catcher_Width = 118.0
Catcher_Height = 15.0
Catcher_CX = 250.0
Catcher_Y = Catcher_Height / 2 + 6   
Catcher_Speed_Manually = 120.0
Catcher_Speed_CHEAT = 180.0
catcher_Color = (1.0, 1.0, 1.0)


# Button definitions
Button_Width = 32.0
Button_Height = 25.0
Button_Y = Window_Height - 60.0

RESET_BTN_CENTER_X = Window_Width * 0.08
PLAY_BTN_CENTER_X  = Window_Width * 0.50
EXIT_BTN_CENTER_X  = Window_Width * 0.92 


# ===================>>> Utility and Collision <<<==========================

def clamp_fn(val, low, high):
    return max(low, min(high, val))


class AABB:

    def __init__(self, X, Y, Width, height):
        self.x = float(X)
        self.y = float(Y)
        self.width = float(Width)
        self.height = float(height)


def has_Collided(Box1, Box2):
    return (
        Box1.x < Box2.x + Box2.width and
        Box1.x + Box1.width > Box2.x and
        Box1.y < Box2.y + Box2.height and
        Box1.y + Box1.height > Box2.y
    )
def Screen_to_World_Conv(Mx, My):
    return Mx, Window_Height - My


# ---------------------->> Midpoint_Line with Zones <<-----------------

def Find_Zone(dx, dy):
    Ax, Ay = abs(dx), abs(dy)

    if dx >= 0 and dy >= 0:      
        return 0 if Ax >= Ay else 1

    elif dx < 0 and dy >= 0:    
        return 3 if Ax >= Ay else 2

    elif dx < 0 and dy < 0:     
        return 4 if Ax >= Ay else 5

    else:                       
        return 7 if Ax >= Ay else 6


def Delta_To_Zone0(dX, dY, zone):
    if zone == 0: return dX, dY
    if zone == 1: return dY, dX
    if zone == 2: return dY, -dX
    if zone == 3: return -dX, dY
    if zone == 4: return -dX, -dY
    if zone == 5: return -dY, -dX
    if zone == 6: return -dY, dX
    if zone == 7: return dX, -dY


def Delta_From_Zone0(x, y, zone):
    if zone == 0: return x, y
    if zone == 1: return y, x
    if zone == 2: return -y, x
    if zone == 3: return -x, y
    if zone == 4: return -x, -y
    if zone == 5: return -y, -x
    if zone == 6: return y, -x
    if zone == 7: return x, -y

#-------------------------> Midpoint Line Algo <---------------------
def Draw_Midpoint_Line(X1, Y1, X2, Y2, R, G, B, Point_Size = 2.0):
    X1, Y1 = int(round(X1)), int(round(Y1))
    X2, Y2 = int(round(X2)), int(round(Y2))
    dX, dY = X2 - X1, Y2 - Y1

    if dX == 0 and dY == 0:
        glColor3f(R, G, B)
        glPointSize(Point_Size )
        glBegin(GL_POINTS)
        glVertex2i(X1, Y1)
        glEnd()
        return

    zone = Find_Zone(dX, dY)
    dX0, dY0 = Delta_To_Zone0(dX, dY, zone)
    dX0, dY0 = abs(dX0), abs(dY0)

    dinit = 2*dY0 - dX0
    IncE = 2 * dY0
    IncNE = 2 * (dY0 - dX0)

    x, y = 0, 0
    glColor3f(R, G, B)
    glPointSize(Point_Size )
    glBegin(GL_POINTS)

    for i in range(dX0 + 1):
        rX, rY = Delta_From_Zone0(x, y, zone)
        glVertex2i(X1 + rX, Y1 + rY)

        if dinit > 0:
            y += 1
            dinit += IncNE
        else:
            dinit += IncE
        x += 1

    glEnd()


# -------------------------------> Draw Shapes <-------------------------------
def draw_diamond_shape(cX, cY, W, H, Color):
    R, G, B = Color
    half_W, half_H = W/2, H/2


    TOP = (cX, cY + half_H)
    Bottom = (cX, cY - half_H)
    Left = (cX - half_W, cY)
    Right = (cX + half_W, cY)


    Draw_Midpoint_Line(*TOP, *Right, R, G, B)
    Draw_Midpoint_Line(*Right, *Bottom, R, G, B)
    Draw_Midpoint_Line(*Bottom, *Left, R, G, B)
    Draw_Midpoint_Line(*Left, *TOP, R, G, B)

def draw_Catcher_shape(cx, cy, top_width, h, Color):
    R, G, B = Color

    const_K = 1.5
    bottom_width = max(10, top_width - const_K * h)

    top_Half = top_width / 2
    bottom_Half = bottom_width / 2

    top_left = (cx - top_Half, cy + h/2)
    bottom_left = (cx - bottom_Half, cy - h/2)
    top_right = (cx + top_Half, cy + h/2)
    bottom_right = (cx + bottom_Half, cy - h/2)

    Draw_Midpoint_Line(*top_left, *top_right, R, G, B)
    Draw_Midpoint_Line(*top_left, *bottom_left, R, G, B)
    Draw_Midpoint_Line(*top_right, *bottom_right, R, G, B)
    Draw_Midpoint_Line(*bottom_left, *bottom_right, R, G, B)

# ------------------------->> BUTTONS(Unified Size) <<---------------------
def draw_Reset_Button():
    R, G, B = (0.0, 1.0, 1.0)

    cx, cy = RESET_BTN_CENTER_X, Button_Y
    w, h = Button_Width, Button_Height


    Top_br = cy + h * 0.45
    Bottom_br = cy - h * 0.45
    Left_br = cx - w * 0.45
    Right_br = cx + w * 0.45

    APEX = (Left_br, cy)
    TOP = (Left_br + w*0.39, Top_br)
    BOT = (Left_br + w*0.39, Bottom_br)
    TAIL = (Left_br + w*0.90, cy)

    Draw_Midpoint_Line(*TOP, *APEX, R, G, B)
    Draw_Midpoint_Line(*BOT, *APEX, R, G, B)
    Draw_Midpoint_Line(*APEX, *TAIL, R, G, B)

def draw_pause_icon():
    R, G, B = (1.0, 0.8, 0.0)
    
    cx, cy = PLAY_BTN_CENTER_X, Button_Y
    width = Button_Width * 0.9
    height = Button_Height * 1.10

    Tip           = (cx + width / 3, cy)
    Left_Top      = (cx - width / 3, cy + height / 2)
    Left_Bottoom  = (cx - width / 3, cy - height / 2)

    Draw_Midpoint_Line(Left_Top[0], Left_Top[1], Tip[0], Tip[1], R, G, B)
    Draw_Midpoint_Line(Left_Bottoom[0], Left_Bottoom[1], Tip[0], Tip[1], R, G, B)
    Draw_Midpoint_Line(Left_Top[0], Left_Top[1], Left_Bottoom[0], Left_Bottoom[1], R, G, B)


def draw_Play_Icon():
    R, G, B = (1.0, 0.8, 0.0)

    cx, cy = PLAY_BTN_CENTER_X, Button_Y
    width, height = Button_Width, Button_Height

    TOP = cy + height * 0.45
    BOT = cy - height * 0.45
    xL_bar = cx - width * 0.20
    xR_bar = cx + width * 0.20

    Draw_Midpoint_Line(xL_bar, BOT, xL_bar, TOP, R, G, B)
    Draw_Midpoint_Line(xR_bar, BOT, xR_bar, TOP, R, G, B)

def draw_exit_button():
    R, G, B = (1.0, 0.0, 0.0)

    Cx, Cy = EXIT_BTN_CENTER_X, Button_Y
    w, h = Button_Width, Button_Height

    Left = Cx - w * 0.45
    Top = Cy + h * 0.45
    Bot = Cy - h * 0.45
    Right = Cx + w * 0.45

    Draw_Midpoint_Line(Left, Bot, Right, Top, R, G, B)
    Draw_Midpoint_Line(Left, Top, Right, Bot, R, G, B)


# =====================>>> Game Logic Functions <<<=========================

def diamond_cbox_aabb():
    return AABB(

        Diamond_CX  -  Diamond_Width / 2,
        Diamond_CY  -  Diamond_Height / 2,
        Diamond_Width,
        Diamond_Height
    )


def catcher_cbox_aabb():
    return AABB(

        Catcher_CX  -  Catcher_Width / 2,
        Catcher_Y   -  Catcher_Height / 2,
        Catcher_Width,
        Catcher_Height
    )

def reset_Diamond(reset_Speed = False):
    global Diamond_CX, Diamond_CY, Diamond_Color,diamond_Speed, diamond_Visiblity
    Half = Diamond_Width / 2
    MARGIN = 40

    Diamond_CX = random.uniform(MARGIN + Half, Window_Width - MARGIN - Half)
    Diamond_CY = Window_Height - 80

    Diamond_Color = (random.random(), random.random(), random.random())

    if reset_Speed:
        diamond_Speed = Diamond_Base_Speed

    diamond_Visiblity = True

def full_reset():
    global Game_State, SCORE, CHEAT_MODE, diamond_Speed, catcher_Color, last_DTime
    SCORE = 0
    Game_State = Game_Playing
    catcher_Color = (1, 1, 1)
    CHEAT_MODE = False

    
    diamond_Speed = Diamond_Base_Speed
    reset_Diamond(True)

    last_DTime = time.time()
    print("Starting over!")


def set_Game_Over():
    global Game_State, catcher_Color, diamond_Visiblity
    Game_State = Game_Over
    catcher_Color = (1, 0, 0)
    diamond_Visiblity = False
    print("Game Over! Score:", SCORE)


# ----------------------->> Display <<-----------------------

def setup_projection():

    glViewport(0, 0, Window_Width, Window_Height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, Window_Width, 0, Window_Height, 0, 1)
    glMatrixMode(GL_MODELVIEW)


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()

    draw_Reset_Button()
    if Game_State != Game_Playing:
        draw_pause_icon()
    else:
        draw_Play_Icon()

    draw_exit_button()

    if diamond_Visiblity:
        draw_diamond_shape(Diamond_CX, Diamond_CY, Diamond_Width, Diamond_Height, Diamond_Color)

    draw_Catcher_shape(Catcher_CX, Catcher_Y, Catcher_Width, Catcher_Height, catcher_Color)

    glutSwapBuffers()

# =======================>> Update(Delta Time) <<=======================

def update_method():
    global last_DTime, Diamond_CY, diamond_Speed, Catcher_CX, SCORE

    t = time.time()

    if last_DTime is None:
        last_DTime = t
        return

    delta_time = t - last_DTime
    last_DTime = t

    if Game_State == Game_Playing:

        # ---> diamond falling <----
        Diamond_CY = Diamond_CY - diamond_Speed * delta_time
        diamond_Speed = diamond_Speed + Diamond_acceleration * delta_time

        if CHEAT_MODE:
            dX = Diamond_CX - Catcher_CX
            cheat_speed = diamond_Speed * 1.6  
            Catcher_CX = Catcher_CX + math.copysign(cheat_speed * delta_time, dX)


        # ----> keep the catcher inside window <-----
        half_W = Catcher_Width / 2
        Catcher_CX = clamp_fn(Catcher_CX, half_W, Window_Width - half_W)

        # collision
        if diamond_Visiblity and has_Collided(diamond_cbox_aabb(), catcher_cbox_aabb()):
            SCORE += 1
            
            print("Score:", SCORE)
            reset_Diamond(False)

        # missed diamond
        if diamond_Visiblity and Diamond_CY - Diamond_Height/2 <= 0:
            set_Game_Over()

    glutPostRedisplay()

# ============================>> Inputs <<===============================

def keyboard_Listener(keys, kx, ky):
    global CHEAT_MODE

    if Game_State == Game_Over:
        return

    if keys in (b'c', b'C'):

        CHEAT_MODE = not CHEAT_MODE
        print(f"Cheat Mode:\n{'ON' if CHEAT_MODE else 'OFF'}")


def special_Key_Listener(key, kx, ky):
    global Catcher_CX

    if Game_State != Game_Playing:
        return
    
    if CHEAT_MODE:
        return
    Half = Catcher_Width / 2

    if key == GLUT_KEY_LEFT:
        Catcher_CX = Catcher_CX - Catcher_Speed_Manually * 0.050

    elif key == GLUT_KEY_RIGHT:
        Catcher_CX = Catcher_CX + Catcher_Speed_Manually * 0.050

    Catcher_CX = clamp_fn(Catcher_CX, Half, Window_Width - Half)


def button_boundbox_aabb(center_X):
    return AABB(

        center_X - Button_Width / 2,
        Button_Y - Button_Height / 2,
        Button_Width,
        Button_Height
    )


def mouse_listener(button, state, Mx, My):
    global Game_State, last_DTime

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:

        wx, wy = Screen_to_World_Conv(Mx, My)
        click_Box = AABB(wx, wy, 1, 1)

        if has_Collided(click_Box, button_boundbox_aabb(RESET_BTN_CENTER_X)):
            full_reset()
            return

        # --------->>> BLOCK PLAY BUTTON WHEN GAME OVER <<<----------
        if has_Collided(click_Box, button_boundbox_aabb(PLAY_BTN_CENTER_X)):
            if Game_State == Game_Over:
                return
            
            if Game_State == Game_Playing:
                Game_State = Game_Paused
                print("Paused")

            else:
                Game_State = Game_Playing
                last_DTime = time.time()
                print("Resumed")
            return

        if has_Collided(click_Box, button_boundbox_aabb(EXIT_BTN_CENTER_X)):
            print("Goodbye! Final Score:", SCORE)
            glutLeaveMainLoop()
#--------------------->>> Main Function<<<--------------------

def initial_gl():
    glClearColor(0, 0, 0, 1)

def main():
    global Catcher_CX

    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(Window_Width, Window_Height)
    glutCreateWindow(b"Catch the Diamonds!")

    initial_gl()
    reset_Diamond(True)
    # ---> Random initial catcher position <---
    Half = Catcher_Width / 2
    Catcher_CX = random.uniform(Half + 40, Window_Width - Half - 40)

    glutDisplayFunc(display)
    glutMouseFunc(mouse_listener)
    glutKeyboardFunc(keyboard_Listener)
    glutSpecialFunc(special_Key_Listener)
    glutIdleFunc(update_method)

    glutMainLoop()

if __name__ == "__main__":
    main()
