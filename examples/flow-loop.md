# PID autotune report: flow-loop

**Plant:** K = 1.2, τ = [1.5] s, θ = 0.4 s, dt = 0.01 s

## 1. Relay feedback test
- Ultimate gain **Ku = 4.446**, ultimate period **Pu = 1.46 s**
- Limit-cycle amplitude a = 0.2864 over 6 cycles

## 2. Step-test FOPDT identification
- K ≈ 1.200, τ ≈ 1.50 s, θ ≈ 0.40 s

## 3. Tuning rules compared (setpoint step, then load disturbance)

| Rule | Kp | Ti (s) | Td (s) | Overshoot % | Rise (s) | Settle 2% (s) | IAE sp | Dist. peak | IAE dist | Settled |
|---|---|---|---|---|---|---|---|---|---|---|
| **zn-pi** ⭐ | 2.001 | 1.22 | 0.00 | 23.9 | 0.49 | 2.4 | 0.93 | 0.121 | 0.18 | yes |
| simc-pi | 1.568 | 1.50 | 0.00 | 4.6 | 0.75 | 2.4 | 0.87 | 0.129 | 0.29 | yes |
| zn-pid | 2.668 | 0.73 | 0.18 | 38.8 | 0.33 | 4.1 | 1.09 | 0.095 | 0.10 | yes |
| zn-some-overshoot | 1.482 | 0.73 | 0.49 | 26.6 | 0.92 | 7.3 | 1.49 | 0.097 | 0.21 | yes |
| tyreus-luyben-pid | 2.021 | 3.21 | 0.23 | 0.0 | 2.04 | 8.0 | 1.29 | 0.105 | 0.48 | yes |
| zn-no-overshoot | 0.889 | 0.73 | 0.49 | 21.8 | 1.29 | 8.8 | 1.74 | 0.119 | 0.34 | yes |
| tyreus-luyben-pi | 1.389 | 3.21 | 0.00 | 0.0 | 4.51 | ∞ | 1.83 | 0.154 | 0.73 | no |

⭐ Recommended: lowest total IAE among rules that settled with overshoot ≤ 25 %.

## 4. Closed-loop response with `zn-pi`

```
   1.235 |    **                                                          
         |      *                                                         
         |---*---***************************----**************************
         |                                  ****                          
         |                                                                
         |                                                                
         |  *                                                             
         |                                                                
         |                                                                
         |                                                                
         |                                                                
   0.000 |**                                                              
          ----------------------------------------------------------------
          t=0                                                  t=23s
```
