# PID autotune report: oven

**Plant:** K = 3.0, τ = [120.0, 30.0, 10.0] s, θ = 15.0 s, dt = 0.5 s

## 1. Relay feedback test
- Ultimate gain **Ku = 2.431**, ultimate period **Pu = 167.00 s**
- Limit-cycle amplitude a = 0.5237 over 6 cycles

## 2. Step-test FOPDT identification
- K ≈ 3.000, τ ≈ 127.82 s, θ ≈ 50.92 s

## 3. Tuning rules compared (setpoint step, then load disturbance)

| Rule | Kp | Ti (s) | Td (s) | Overshoot % | Rise (s) | Settle 2% (s) | IAE sp | Dist. peak | IAE dist | Settled |
|---|---|---|---|---|---|---|---|---|---|---|
| zn-pid | 1.459 | 83.50 | 20.88 | 50.1 | 39.00 | 271.0 | 96.33 | 0.188 | 18.45 | yes |
| zn-some-overshoot | 0.810 | 83.50 | 55.67 | 25.4 | 75.50 | 681.0 | 132.01 | 0.200 | 41.09 | yes |
| zn-pi | 1.094 | 139.17 | 0.00 | 46.8 | 48.00 | 663.5 | 137.08 | 0.275 | 40.82 | yes |
| **simc-pi** ⭐ | 0.418 | 127.82 | 0.00 | 5.3 | 116.50 | 341.5 | 113.58 | 0.389 | 91.59 | yes |
| zn-no-overshoot | 0.486 | 83.50 | 55.67 | 21.8 | 111.00 | 789.0 | 154.72 | 0.270 | 67.46 | yes |
| tyreus-luyben-pid | 1.105 | 367.40 | 26.51 | 0.0 | 74.50 | 765.0 | 106.68 | 0.223 | 94.34 | no |
| tyreus-luyben-pi | 0.760 | 367.40 | 0.00 | 0.7 | 80.50 | ∞ | 148.32 | 0.349 | 138.99 | no |

⭐ Recommended: lowest total IAE among rules that settled with overshoot ≤ 25 %.

## 4. Closed-loop response with `simc-pi`

```
   1.052 |       *****                                                    
         |------*-----**********************---------*********************
         |     *                                   **                     
         |    *                             *    **                       
         |                                   *  *                         
         |                                    **                          
         |   *                                                            
         |                                                                
         |                                                                
         |  *                                                             
         |                                                                
   0.000 |**                                                              
          ----------------------------------------------------------------
          t=0                                                  t=2100s
```
