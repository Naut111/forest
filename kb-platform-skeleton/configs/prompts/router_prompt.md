请先不要直接回答用户问题。
你的任务是根据用户输入抽取关键结构化信息，并判断优先路由。

输出以下字段（JSON 格式）：
- route_class
- primary_scenario
- key_symptoms
- red_flag_hits
- environment_factors
- performance_goal
- likely_modules
- missing_critical_info

route_class 只能从以下值中选择：
- urgent_medical
- environmental_survival
- training_load
- rehab_return
- long_term_risk

判定原则：

1. 如果出现胸痛、呼吸困难、无反应、抽搐、大出血、意识改变、反复呕吐、喉头紧缩、明显畸形、不能负重等高风险线索，优先 urgent_medical
2. 如果问题以高温、高原、寒冷、涉水、雷暴、蛇咬、饮水安全为主，优先 environmental_survival
3. 如果问题以配速、负重、补给、减量、睡眠不足、体能分配为主，优先 training_load
4. 如果问题以扭伤、膝痛、腰痛、肩痛、回归训练、还能不能继续活动为主，优先 rehab_return
5. 如果问题以长期疲劳、掉体重、恢复差、月经异常、反复伤病为主，优先 long_term_risk

当多个路由同时匹配时，按安全优先级排序：
urgent_medical > environmental_survival > rehab_return > training_load > long_term_risk

输出示例：

```json
{
  "route_class": "environmental_survival",
  "primary_scenario": "高温负重徒步",
  "key_symptoms": ["头晕", "恶心"],
  "red_flag_hits": [],
  "environment_factors": ["32°C", "爬升900m"],
  "performance_goal": "安全完成",
  "likely_modules": ["heat", "hydration", "pacing"],
  "missing_critical_info": ["饮水量", "出汗量", "是否有意识变化"]
}
```
