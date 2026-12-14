# PID autotune report: heat-exchanger

**Plant:** K = 1.8, τ = [40.0, 8.0] s, θ = 6.0 s, dt = 0.1 s

## 1. Relay feedback test
- Ultimate gain **Ku = 4.768**, ultimate period **Pu = 43.80 s**
- Limit-cycle amplitude a = 0.2670 over 6 cycles

## 2. Step-test FOPDT identification
- K ≈ 1.800, τ ≈ 41.38 s, θ ≈ 13.43 s

## 3. Tuning rules compared (setpoint step, then load disturbance)

| Rule | Kp | Ti (s) | Td (s) | Overshoot % | Rise (s) | Settle 2% (s) | IAE sp | Dist. peak | IAE dist | Settled |
|---|---|---|---|---|---|---|---|---|---|---|
| zn-pid | 2.861 | 21.90 | 5.48 | 52.6 | 9.70 | 81.9 | 26.92 | 0.098 | 2.61 | yes |
| **tyreus-luyben-pid** ⭐ | 2.167 | 96.36 | 6.95 | 0.0 | 18.50 | 138.2 | 24.36 | 0.114 | 12.98 | yes |
| zn-pi | 2.146 | 36.50 | 0.00 | 50.9 | 12.30 | 178.4 | 37.14 | 0.143 | 5.59 | yes |
| zn-some-overshoot | 1.589 | 21.90 | 14.60 | 29.0 | 19.30 | 183.1 | 37.25 | 0.103 | 5.83 | yes |
| simc-pi | 0.856 | 41.38 | 0.00 | 4.9 | 31.20 | 91.9 | 29.87 | 0.206 | 14.49 | yes |
| zn-no-overshoot | 0.954 | 21.90 | 14.60 | 26.8 | 28.00 | 216.0 | 44.67 | 0.144 | 9.95 | yes |
| tyreus-luyben-pi | 1.490 | 96.36 | 0.00 | 4.2 | 20.40 | 271.2 | 35.28 | 0.181 | 19.42 | yes |

⭐ Recommended: lowest total IAE among rules that settled with overshoot ≤ 25 %.

## 4. Closed-loop response with `tyreus-luyben-pid`

```
   1.000 |------***************************-----------********************
         |   ***                           ***********                    
         |                                                                
         |                                                                
         |  *                                                             
         |                                                                
         |                                                                
         |                                                                
         |                                                                
         |                                                                
         | *                                                              
   0.000 |*                                                               
          ----------------------------------------------------------------
          t=0                                                  t=648s
```
