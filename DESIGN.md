# 🎨 Color Scheme & Design Reference

## Color Palette

### Primary Colors
```
Background Gradient:
- Start: #0f2027 (Deep Ocean)
- Middle: #203a43 (Teal Shadow)
- End: #2c5364 (Storm Blue)

Accent Gradient:
- Primary: #667eea (Soft Purple)
- Secondary: #764ba2 (Rich Purple)

Success Gradient:
- Start: #11998e (Teal)
- End: #38ef7d (Light Green)
```

### Status Colors
```
✅ Success: #4ade80 (Emerald Green)
⚠️ Warning: #fbbf24 (Amber)
🔵 Info: #60a5fa (Sky Blue)
❌ Error: #f87171 (Rose Red)
```

### Text Colors
```
Primary Text: #ffffff (White)
Secondary Text: #e0e0e0 (Light Gray)
Tertiary Text: #b0b0b0 (Medium Gray)
Muted Text: #4a5568 (Dark Gray)
```

### Chart Colors
```
Theme Options:
1. plotly (Default Plotly colors)
2. viridis (Purple-Green-Yellow)
3. plasma (Purple-Orange-Yellow)
4. inferno (Black-Red-Yellow)
5. magma (Black-Purple-White)
6. cividis (Blue-Yellow)

Network Clusters:
- Cluster 1: #FF6F61 (Coral)
- Cluster 2: #6B5B95 (Purple)
- Cluster 3: #88B04B (Green)
- Cluster 4: #F7CAC9 (Light Pink)
- Cluster 5: #92A8D1 (Blue Gray)
- Cluster 6: #955251 (Brown)
- Cluster 7: #FFA07A (Light Salmon)
- Cluster 8: #20B2AA (Light Sea Green)
```

## Typography

### Font Families
```css
Primary: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif
Monospace: 'Courier New', monospace
```

### Font Sizes
```
Headers:
- H1: Large (default with shadow)
- H2/H3: Medium (600 weight)
- H4: Small (500 weight)

Metrics:
- Value: 32px (700 weight)
- Label: 14px (600 weight, uppercase)

Body:
- Regular: Default
- Code: Monospace
```

## UI Components

### Metrics Cards
```
Background: Transparent with backdrop blur
Border: 1px solid rgba(255, 255, 255, 0.1)
Border Radius: 15px
Shadow: 0 8px 32px rgba(0, 0, 0, 0.3)
Padding: 20px
```

### Buttons
```
Primary Button:
- Background: Linear gradient (purple)
- Hover: Lift effect (-3px translateY)
- Shadow: 0 4px 15px rgba(102, 126, 234, 0.4)

Download Button:
- Background: Linear gradient (green)
- Hover: Lift effect
- Shadow: 0 4px 15px rgba(17, 153, 142, 0.4)
```

### Tabs
```
Inactive:
- Background: rgba(255, 255, 255, 0.05)
- Color: #b0b0b0

Active:
- Background: Purple gradient
- Color: white
- Border: 1px solid rgba(102, 126, 234, 0.5)
```

### Data Tables
```
Border Radius: 12px
Border: 1px solid rgba(255, 255, 255, 0.1)
Overflow: Hidden
Background: Semi-transparent
```

### Alert Boxes
```
Border Radius: 12px
Border Left: 5px solid (status color)
Padding: 15px
Backdrop Filter: blur(10px)
Background: rgba(status-color, 0.1)
```

### Scrollbar
```
Width: 10px
Track: rgba(255, 255, 255, 0.05)
Thumb: rgba(102, 126, 234, 0.5)
Thumb Hover: rgba(102, 126, 234, 0.7)
Border Radius: 5px
```

## Chart Styling

### Plotly Charts
```css
plot_bgcolor: 'rgba(0,0,0,0)' (transparent)
paper_bgcolor: 'rgba(0,0,0,0)' (transparent)
font.color: '#e0e0e0' (light gray)
```

### Matplotlib Charts
```python
ax.set_facecolor('#1a1a2e')  # Dark blue
node_color: '#667eea'  # Purple
edge_color: '#4a5568'  # Gray
font_color: 'white'
```

## Animation & Effects

### Transitions
```css
All transitions: 0.3s ease
Hover lift: translateY(-3px)
Shadow expansion on hover
```

### Hover States
```
Buttons: Gradient reversal + lift + shadow
Cards: Slight background lightening
Links: Color change
```

## Responsive Breakpoints

### Column Layouts
```
Dashboard Metrics: 4 columns (desktop)
Charts: 2 columns (desktop)
Export Options: 3 columns (desktop)

Mobile: Auto-stacks to single column
```

## Accessibility

### Contrast Ratios
```
White on Dark Background: ≥7:1 (AAA)
Light Gray on Dark: ≥4.5:1 (AA)
Colored Text: Tested for readability
```

### Visual Indicators
```
✅ Success states: Green + checkmark
⚠️ Warnings: Yellow + warning icon
❌ Errors: Red + X icon
ℹ️ Info: Blue + info icon
```

## Usage Guidelines

### When to Use Each Color:
```
Purple Gradient: Primary actions, branding
Green Gradient: Downloads, success confirmations
Blue: Informational messages
Yellow: Warnings, caution
Red: Errors, critical alerts
Gray: Secondary text, disabled states
```

### Chart Selection:
```
viridis: General purpose, colorblind-friendly
plasma: High contrast needed
inferno: Heat maps, intensity
magma: Professional presentations
cividis: Colorblind-safe alternative
plotly: Multi-category data
```

---

**Design System Version**: 2.0  
**Last Updated**: December 8, 2025
