## 8.1 Courant-Friedrichs-Lewy (CFL) condition

The time step must be selected according to the Courant-Friedrichs-Lewy (CFL) condition.

Using the constitutive relations introduced in [Constitutive Relations](../theory/02_constitutive_relations.md), the wave speed for the one-dimensional model is derived in [One-Dimensional Propagation](../theory/03_one_dimensional_propagation.md):

$$
v = \frac{1}{\sqrt{\mu \epsilon}}
$$

In a single time interval $\Delta t$, the wave travels a physical distance:

$$
d = v \Delta t
$$

## 8.2 CFL stability condition in 1D

For the one-dimensional Yee grid in a homogeneous medium, the CFL stability condition is:

$$
v \frac{\Delta t}{\Delta z} \leq 1
$$

which becomes the following relation for a homogeneous, non-dispersive medium:

$$
\boxed{
\Delta t \leq \Delta z \sqrt{\mu\epsilon}
}
$$

## 8.3 Courant number

The Courant number $S$ is introduced to simplify the selection and implementation of the time step.

$$
S = \frac{v \Delta t}{\Delta z}
$$

with:

$$
S \leq 1
$$

The time step can then be calculated using:

$$
\Delta t = S \frac{\Delta z}{v}
$$


For simulations involving multiple homogeneous, non-dispersive media, the time step must satisfy the CFL condition for the fastest wave speed. Therefore, we define the maximum wave speed as $v_{\max}=\max(v_1,v_2,\ldots,v_M)$, where $v_j$ is the wave speed in medium $j$ and $M$ is the number of distinct media.

The time step is then calculated using 

$$
\Delta t=S\frac{\Delta z}{v_{\max}}
$$

with $0<S\leq1$.
