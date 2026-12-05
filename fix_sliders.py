# Python script to fix slider decoupling
with open('dashboard/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Tab 7 HTML slider: change oninput to onTailRiskStressSliderChange(this.value)
old_tab7_slider = 'id="stress-shock-slider" min="-50" max="-5" step="1" value="-20" oninput="onStressSliderChange(this.value)"'
new_tab7_slider = 'id="stress-shock-slider" min="-50" max="-5" step="1" value="-20" oninput="onTailRiskStressSliderChange(this.value)"'
if old_tab7_slider in content:
    content = content.replace(old_tab7_slider, new_tab7_slider)
    print("Updated Tab 7 slider oninput attribute.")
else:
    print("Warning: old_tab7_slider pattern not found.")

# 2. Update the second onStressSliderChange function (around line 5924) to onTailRiskStressSliderChange
old_func_def = 'function onStressSliderChange(val) {'
new_func_def = 'function onTailRiskStressSliderChange(val) {'
if old_func_def in content:
    content = content.replace(old_func_def, new_func_def, 1)
    print("Updated line 5924 function definition to onTailRiskStressSliderChange.")
else:
    print("Warning: old_func_def not found.")

# 3. In applyStressScenario, update onStressSliderChange(val) to onTailRiskStressSliderChange(val)
old_scenario_call = 'onStressSliderChange(val);'
new_scenario_call = 'onTailRiskStressSliderChange(val);'
if old_scenario_call in content:
    content = content.replace(old_scenario_call, new_scenario_call, 1)
    print("Updated applyStressScenario call to onTailRiskStressSliderChange.")
else:
    print("Warning: old_scenario_call not found.")

# 4. In auto-init timeout at the bottom, update to onTailRiskStressSliderChange(-20)
old_auto_init = "setTimeout(() => { if (typeof onStressSliderChange === 'function') onStressSliderChange(-20); }, 600);"
new_auto_init = "setTimeout(() => { if (typeof onTailRiskStressSliderChange === 'function') onTailRiskStressSliderChange(-20); }, 600);"
if old_auto_init in content:
    content = content.replace(old_auto_init, new_auto_init)
    print("Updated auto-init timeout at the bottom.")
else:
    print("Warning: old_auto_init not found.")

with open('dashboard/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Decoupling completed successfully!")
