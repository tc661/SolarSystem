import matplotlib.pyplot as plt
import numpy as np
import matplotlib.animation as animation
from mpl_toolkits.mplot3d import Axes3D
import random
import os
from datetime import datetime

class SolarSystem():
    """This class creates the SolarSystem object."""
    def __init__(self):
        """With self you can access private attributes of the 
        object."""
        self.size = 10000
        self.planets = []
        self.fig = plt.figure()
        self.fig.patch.set_facecolor('black')
        self.ax  = Axes3D(self.fig, auto_add_to_figure=False)
        self.fig.add_axes(self.ax)
        self.ax.set_facecolor('black')
        self.ax.grid(True, color='white')
        self.ax.tick_params(axis='both', colors='white')
        self.dT = 1

    def add_planet(self, planet):
        """Every time a planet is created it gets put in
        the array."""
        self.planets.append(planet)

    def update_planets(self):
        """This method moves and draws all of the planets."""
        self.ax.clear()
        self.ax.set_facecolor('black')
        for planet in self.planets:
            planet.move()
            planet.draw()

    def fix_axes(self):
        """The axes would change with each iteration
        otherwise."""
        self.ax.set_xlim((-self.size/2, self.size/2))
        self.ax.set_ylim((-self.size/2, self.size/2))
        self.ax.set_zlim((-self.size/2, self.size/2))

    def gravity_planets(self):
        """This method calculated gravity interaction for
        every planet."""
        for i, first in enumerate(self.planets):
            for second in self.planets[i+1:]:
                first.gravity(second)


class Planet():
    """This class creates the Planet object."""
    def __init__(
            self,
            SolarSys,
            mass,
            color,
            trace=True,
            position=(0, 0, 0),
            velocity=(0, 0, 0),
    ):
        self.SolarSys = SolarSys
        self.mass = mass
        self.position = position
        self.positions_trace = [self.position] # Stores the path
        self.velocity = velocity
        self.color = color
        self.trace = trace
        # The planet is automatically added to the Solar Sys.
        self.SolarSys.add_planet(self)
        

    def move(self):
        """The planet is moved based on the velocity."""
        self.position = (
            self.position[0]+self.velocity[0]*SolarSys.dT,
            self.position[1]+self.velocity[1]*SolarSys.dT,
            self.position[2]+self.velocity[2]*SolarSys.dT
        )
        self.positions_trace.append(self.position)

    def draw(self):
        """The method to draw the planet."""
        self.SolarSys.ax.plot(
            *self.position,
            marker="o",
            markersize=10,
            color=self.color
        )
        if self.trace:
            # Draw the trace for the planet's path
            trace_positions = np.array(self.positions_trace).T
            self.SolarSys.ax.plot(trace_positions[0], trace_positions[1], trace_positions[2],
                                color = self.color, alpha=0.6)

    def gravity(self, other):
        """The method to compute gravitational force for two
        planets. numpy module is used to handle vectors."""
        distance = np.subtract(other.position, self.position)
        distanceMag = np.linalg.norm(distance)
        distanceUnit = np.divide(distance, distanceMag)
        forceMag = self.mass*other.mass / (distanceMag**2)
        force = np.multiply(distanceUnit, forceMag)
        # Switch makes force on self opposite to other
        switch = 1
        for body in self, other:
            acceleration = np.divide(force, body.mass)
            deltaVelocity = np.multiply(acceleration,
                                        SolarSys.dT*switch)
            body.velocity = np.add(body.velocity,
                                   deltaVelocity)
            switch *= -1


class Sun(Planet):
    """This class is inherited from Planet. Everything is
    the same as in planet, except that the position of the
    sun is fixed. Also, the color is yellow."""
    def __init__(
            self,
            SolarSys,
            mass=1e7,
            position=(0, 0, 0),
            velocity=(0, 0, 0)
    ):
        super(Sun, self).__init__(SolarSys, mass,
                                  position, velocity)
        self.color = "yellow"

    def move(self):
        self.position = self.position


class Asteroid(Planet):
    def __init__(
            self,
            SolarSys,
            mass,
            color,
            trace=False,
            position=(0,0,0),
            velocity=(0,0,0),
    ):
        super().__init__(SolarSys, mass, color, trace, position, velocity) # Removes the trace for asteroids


def create_asteroid_belt(SolarSys, num_asteroids):
    '''Creates asteroids randomly in the belt'''
    for i in range(num_asteroids):
        distance = random.uniform(2900, 3400) # Asteroids between Mars and comet
        angle=random.uniform(0,2*np.pi)
        position_x = np.cos(angle)*distance
        position_y = np.sin(angle)*distance
        velocity_x = random.uniform(-3, 3) - 60*np.sin(angle)
        velocity_y = random.uniform(-3, 3) + 60*np.cos(angle)
        velocity_z = random.uniform(-0.5,0.5) # Stays approximately in orbital plane
        asteroid_mass = random.uniform(1e1,1e2) # Small mass for asteroids
        asteroid_color = "gray"
        Asteroid(SolarSys, mass=asteroid_mass, color=asteroid_color, trace=False,
                 position=(position_x, position_y, 0), velocity=(velocity_x, velocity_y, velocity_z))


SolarSys = SolarSystem()



mercury = Planet(
    SolarSys,
    mass=3e2,
    color = "purple",
    position=(-1500, 0, 0), 
    velocity=(0, -50, 0)
)

venus = Planet(
    SolarSys,
    mass=7e2,
    color = "orange",
    position=(2000, 0, 0),
    velocity=(0, 45, 0)
)

earth = Planet(
    SolarSys,
    mass=1e3,
    color = "blue",
    position=(0, -2200, 0),
    velocity=(-50, 0, 0)
)

mars = Planet(
    SolarSys,
    mass=1.5e3,
    color = "red",
    position=(2700,0, 0),
    velocity=(0, 60, 0)
)

comet = Planet(
    SolarSys,
    mass=1,
    color ="black",
    position=(3500,500,800),
    velocity=(-20,-30,50)
)

sun = Sun(SolarSys)

create_asteroid_belt(SolarSys, 40)


def animate(i):
    print("The frame is:", i)
    SolarSys.update_planets()
    SolarSys.gravity_planets()
    SolarSys.fix_axes()


# This calls the animate function and creates animation.
anim = animation.FuncAnimation(SolarSys.fig, animate,
                               frames=300, interval=100)

# This prepares the writer for the animation.
writervideo = animation.FFMpegWriter(fps=60)


timestamp=(datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
#This saves the animation.
save_directory = r"C:\Users\tobyd\Downloads\Cambridge\Programming\Planets"
filename = os.path.join(save_directory, f"planets_animation-{timestamp}.mp4")
anim.save(filename, writer=writervideo, dpi=400)

#Changes:
# Changed from Euler method to second method by swapping order of update_planets and gravity_planets
# Added an additional parameter for planets to determine color
# Change to Leapfrog method
# Changed colors of background / grid etc
# Added translucent paths to show how planets deviate from their original path
# Changed planets to better represent our solar system with planets orbiting in a single plane
# Added an orbiting comet that doesnt stick to the plane
# Added an asteroid belt of 40 untraced asteroids with randomised position and velocity using uniform distributions
