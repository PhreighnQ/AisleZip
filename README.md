# 🛒 GroceryOptima MVP

**Multi-Store Shopping Optimization App - Built in 10 Hours**

GroceryOptima helps you find the most efficient places to buy your groceries by optimizing for cost, time, or a balanced approach across multiple stores in the Rockford, IL area.

## 🚀 Features

### Core Optimization
- **Smart Grocery List Parsing** - Handles quantities, units, and item names
- **Multi-Store Optimization** - Assigns items to the best stores automatically
- **Route Optimization** - Calculates optimal store sequence using nearest neighbor algorithm
- **Cost vs Time Analysis** - Compare different optimization scenarios
- **Fuel Cost Calculation** - Includes traffic, weather, parking, and toll factors

### User Interface
- **Intuitive Input Forms** - Easy grocery list entry with examples
- **Real-time Preferences** - Adjust max stores, distance, and optimization type
- **Comprehensive Results** - Store breakdowns, route information, and cost analysis
- **Interactive Map** - Visual representation of store locations and optimized routes
- **Scenario Comparison** - Side-by-side analysis of different optimization approaches

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.x (for local HTTP server)
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Quick Start
1. **Clone or download** the project files
2. **Navigate** to the project directory
3. **Start the local server**:
   ```bash
   python -m http.server 8000
   ```
4. **Open your browser** and go to:
   ```
   http://localhost:8000/frontend/index.html
   ```

### File Structure
```
Grocery Estimator/
├── frontend/
│   ├── index.html          # Main application interface
│   ├── styles.css          # Application styling
│   └── script.js           # Core optimization logic
├── data/
│   ├── stores.json         # Store locations and data
│   └── products.json       # Product catalog and pricing
└── README.md               # This file
```

## 📖 Usage Guide

### 1. Enter Your Grocery List
- Type items one per line or separate with commas
- Support for quantities and units (e.g., "2 lbs apples", "1 dozen eggs")
- Examples:
  ```
  Milk, Bread, Eggs
  Chicken Breast
  Bananas, Apples
  Pasta, Tomato Sauce
  ```

### 2. Set Your Preferences
- **Maximum Stores**: 1-5 stores (default: 3)
- **Maximum Distance**: 5-50 miles from Rockford center (default: 25)
- **Optimization Type**:
  - **Cost**: Lowest total price
  - **Time**: Fastest trip
  - **Balanced**: Cost vs time optimization
- **Fuel Cost**: Cost per mile (default: $0.15)

### 3. Run Optimization
- Click "🚀 Optimize Shopping Trip"
- View results including:
  - Summary cards (total cost, time, fuel, savings)
  - Store-by-store breakdown
  - Optimized route with distances
  - Scenario comparison table
  - Interactive map visualization

## 🗺️ Sample Data

### Stores (Rockford, IL Area)
- **Walmart Supercenter** - Low prices, wide selection
- **Meijer** - Competitive pricing, good quality
- **Kroger** - Traditional grocery, loyalty programs
- **Aldi** - Budget-friendly, limited selection
- **Fresh Thyme** - Organic focus, higher prices
- **Woodman's** - Bulk options, competitive pricing
- **Target** - Convenience, good for essentials
- **Jewel-Osco** - Traditional grocery, good sales
- **Save-A-Lot** - Budget grocery, basic items
- **Fresh Market** - Premium quality, specialty items

### Products
- **Dairy**: Milk, cheese, yogurt, eggs
- **Produce**: Fruits, vegetables, herbs
- **Meat**: Chicken, beef, pork, fish
- **Pantry**: Pasta, rice, canned goods, spices
- **Beverages**: Water, juice, soda, coffee

## 🔧 Technical Details

### Optimization Algorithm
- **Store Assignment**: Greedy algorithm with weighted scoring
- **Route Optimization**: Nearest neighbor algorithm
- **Distance Calculation**: Haversine formula for geographic coordinates
- **Cost Modeling**: Multi-factor fuel cost including traffic, weather, parking, tolls

### Data Sources
- **Mock Data**: All store and product data is simulated for MVP
- **Coordinates**: Real Rockford, IL area coordinates
- **Pricing**: Realistic price variations based on store type
- **Availability**: Probability-based product availability per store

## 🎯 Optimization Scenarios

### Cost-Optimized
- Prioritizes lowest grocery prices
- May use more stores for better deals
- Higher fuel costs but lower total cost

### Time-Optimized
- Focuses on fastest shopping experience
- Prefers closer stores with efficient layouts
- May have higher total cost but saves time

### Balanced
- Equal weighting of cost and time factors
- Good compromise for most users
- Moderate store count and distance

### Store-Count Optimized
- Minimizes number of stores visited
- Convenient for busy shoppers
- May have higher individual item costs

## 🚧 MVP Limitations

### What's Included
- Core optimization algorithm
- Basic UI with all essential features
- Mock data for Rockford, IL area
- Local HTML/CSS/JavaScript implementation

### What's Not Included (Future Versions)
- Real-time store data and pricing
- Google Maps integration
- User accounts and saved lists
- Cloud deployment
- Advanced routing algorithms
- Real-time inventory updates

## 🐛 Troubleshooting

### Common Issues
1. **"Failed to load application data"**
   - Ensure Python server is running
   - Check that `data/` folder contains JSON files
   - Refresh the browser page

2. **Map not displaying**
   - Check browser console for JavaScript errors
   - Ensure all files are loaded correctly
   - Try clearing browser cache

3. **Optimization not working**
   - Verify grocery list input is not empty
   - Check that items match available products
   - Ensure preferences are set within valid ranges

### Browser Compatibility
- **Chrome**: Full support
- **Firefox**: Full support
- **Safari**: Full support
- **Edge**: Full support
- **Internet Explorer**: Not supported

## 🚀 Future Enhancements

### Phase 2 (Post-MVP)
1. **Real Data Integration**
   - Live store inventory and pricing
   - Google Maps API integration
   - Real-time traffic data

2. **Advanced Features**
   - User accounts and saved lists
   - Recipe-based shopping lists
   - Dietary restriction filtering
   - Coupon and deal integration

3. **Mobile App**
   - React Native or Flutter app
   - GPS navigation integration
   - Push notifications for deals

4. **Cloud Infrastructure**
   - AWS deployment
   - Database integration
   - API endpoints for mobile apps

## 📝 Development Notes

### Built With
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Data**: Local JSON files
- **Server**: Python HTTP server
- **Algorithm**: Custom optimization engine

### Performance
- **Optimization Speed**: < 1 second for typical lists
- **Memory Usage**: Minimal (client-side only)
- **Scalability**: Limited by client-side processing

### Code Quality
- **Modular Design**: Separated concerns (UI, logic, data)
- **Error Handling**: Comprehensive error checking
- **Documentation**: Inline code comments
- **Testing**: Manual testing with sample data

## 🤝 Contributing

This is an MVP built in 10 hours for demonstration purposes. For production use, consider:

1. **Code Review**: Professional code review and testing
2. **Security**: Input validation and sanitization
3. **Performance**: Algorithm optimization and caching
4. **Accessibility**: WCAG compliance and screen reader support
5. **Testing**: Automated testing suite

## 📄 License

This project is built for educational and demonstration purposes. Please respect the time and effort put into creating this MVP.

---

**Built with ❤️ in 10 hours for the GroceryOptima concept**

*Last Updated: August 2025*
*Version: MVP 1.0*
