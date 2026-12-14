# PID autotune report: tank-level

**Plant:** K = 0.9, τ = [25.0] s, θ = 2.0 s, dt = 0.05 s

## 1. Relay feedback test
- Ultimate gain **Ku = 18.144**, ultimate period **Pu = 7.80 s**
- Limit-cycle amplitude a = 0.0702 over 6 cycles

## 2. Step-test FOPDT identification
- K ≈ 0.900, τ ≈ 25.01 s, θ ≈ 1.98 s

## 3. Tuning rules compared (setpoint step, then load disturbance)

| Rule | Kp | Ti (s) | Td (s) | Overshoot % | Rise (s) | Settle 2% (s) | IAE sp | Dist. peak | IAE dist | Settled |
|---|---|---|---|---|---|---|---|---|---|---|
| **simc-pi** ⭐ | 7.019 | 15.84 | 0.00 | 12.6 | 3.45 | 29.2 | 5.58 | 0.038 | 0.68 | yes |
| tyreus-luyben-pid | 8.247 | 17.16 | 1.24 | 7.9 | 4.75 | 39.6 | 5.93 | 0.027 | 0.62 | yes |
| zn-pi | 8.165 | 6.50 | 0.00 | 47.2 | 2.40 | 20.8 | 6.57 | 0.034 | 0.25 | yes |
| tyreus-luyben-pi | 5.670 | 17.16 | 0.00 | 6.7 | 4.80 | 33.1 | 6.01 | 0.042 | 0.91 | yes |
| zn-pid | 10.886 | 3.90 | 0.98 | 53.9 | 1.70 | 27.9 | 7.15 | 0.025 | 0.16 | yes |
| zn-some-overshoot | 6.048 | 3.90 | 2.60 | 44.5 | 3.85 | 52.2 | 10.63 | 0.026 | 0.37 | yes |
| zn-no-overshoot | 3.629 | 3.90 | 2.60 | 46.8 | 5.45 | 78.9 | 14.33 | 0.037 | 0.70 | yes |

⭐ Recommended: lowest total IAE among rules that settled with overshoot ≤ 25 %.

## 4. Closed-loop response with `simc-pi`

```
   1.122 |  *                                                             
         |---******************************-******************************
         |                                 *                              
         | *                                                              
         |                                                                
         |                                                                
         |                                                                
         |                                                                
         |                                                                
         |                                                                
         |                                                                
   0.000 |*                                                               
          ----------------------------------------------------------------
          t=0                                                  t=324s
```
