# 🪙 Blockchain Transaction Visualizer

A professional-grade blockchain transaction analysis and visualization platform built with Streamlit.

**Developed by: Santhosh R (927623BAD098)**

## ✨ Features

### 📊 Dashboard
- Real-time transaction metrics and KPIs
- Data quality assessment
- Interactive data preview with filtering
- Automated data cleaning

### 📈 Advanced Analytics
- **Category Analysis**: Visual breakdown of transactions by category
- **Merchant Intelligence**: Top merchants by transaction volume
- **Temporal Analysis**: Monthly transaction trends
- **Geographic Insights**: Location-based transaction distribution

### 🔗 Network Analysis
- Interactive transaction flow visualization
- Network topology metrics (nodes, edges, density)
- Community detection and cluster analysis
- Relationship mapping between wallets and merchants

### 🚨 Fraud Detection
- Duplicate transaction detection
- High-value transaction flagging (statistical anomaly detection)
- Data integrity scoring
- Suspicious pattern identification

### 📤 Export Capabilities
- Download cleaned datasets (CSV)
- Export suspicious transactions (JSON)
- Extract duplicate records
- Timestamped file naming

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or download this project**
   ```powershell
   cd e:\ssf
   ```

2. **Install required packages**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Verify dataset**
   Ensure `ssf_dataset.csv` is in the project directory

## 💻 Running the Application

### Method 1: Command Line
```powershell
streamlit run app.py
```

### Method 2: Custom Port
```powershell
streamlit run app.py --server.port 8501
```

### Method 3: With Browser Auto-open
```powershell
streamlit run app.py --server.headless false
```

The application will open in your default browser at `http://localhost:8501`

## 📂 Project Structure

```
e:\ssf\
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── ssf_dataset.csv        # Sample transaction dataset
└── README.md              # This file
```

## 📋 Dataset Format

Your CSV file should contain the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `AccountNumber` | Unique account identifier | ACC001 |
| `TransactionDate` | Date of transaction | 01/01/2025 |
| `Amount` | Transaction amount | 150.50 |
| `Category` | Transaction category | Shopping |
| `Merchant` | Merchant name | Amazon |
| `Location` | Transaction location | New York |
| `FromAccount` | Source account | ACC001 |
| `ToAccount` | Destination account | MERCH_AMZ |

## 🎨 UI Features

### Professional Design
- **Gradient Background**: Modern purple gradient theme
- **Card-Based Layout**: Clean, organized sections
- **Interactive Charts**: Plotly-powered visualizations
- **Responsive Design**: Works on all screen sizes
- **Tab Navigation**: Organized content structure

### Customization Options
- Multiple chart color themes
- Advanced analytics toggle
- Custom file upload support
- Real-time data refresh

## 🛠️ Technologies Used

- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **Matplotlib & Seaborn**: Statistical graphics
- **NetworkX**: Network graph analysis
- **NumPy**: Numerical computing

## 📊 Usage Guide

### 1. Upload Data
- Click "Upload Dataset (CSV)" in the sidebar
- Select your transaction CSV file
- Or use the default `ssf_dataset.csv`

### 2. Explore Dashboard
- View key metrics and transaction statistics
- Check data quality score
- Preview your dataset

### 3. Analyze Trends
- Navigate to "Analytics" tab
- Explore category distributions
- Review merchant performance
- Analyze temporal trends

### 4. Visualize Networks
- Go to "Network Analysis" tab
- View transaction flow graphs
- Explore detected clusters
- Analyze community structures

### 5. Detect Fraud
- Open "Fraud Detection" tab
- Review duplicate transactions
- Check high-value anomalies
- Assess data integrity

### 6. Export Results
- Switch to "Export" tab
- Download cleaned data
- Export flagged transactions
- Save analysis results

## 🔧 Configuration

### Settings (in Sidebar)
- **Chart Theme**: Choose from multiple color schemes
- **Advanced Analytics**: Toggle detailed analysis
- **Quick Stats**: Real-time metrics display

## 📈 Performance Tips

1. **Large Datasets**: The app caches data for better performance
2. **Network Analysis**: Limited to first 100 transactions for speed
3. **Cluster Detection**: Automatically adjusts algorithm based on data size

## 🐛 Troubleshooting

### Application won't start
```powershell
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Port already in use
```powershell
# Use a different port
streamlit run app.py --server.port 8502
```

### Data not loading
- Ensure CSV file is properly formatted
- Check for missing required columns
- Verify file encoding is UTF-8

## 🔐 Security Notes

- All data processing happens locally
- No data is sent to external servers
- Transaction data remains private

## 📄 License

This project is developed for educational and analytical purposes.

## 👨‍💻 Developer

**Santhosh R**  
Student ID: 927623BAD098

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the dataset format requirements
3. Ensure all dependencies are installed

## 🎯 Future Enhancements

- [ ] Machine learning-based fraud prediction
- [ ] Real-time transaction monitoring
- [ ] Multi-currency support
- [ ] Advanced anomaly detection algorithms
- [ ] API integration capabilities
- [ ] Database connectivity

## 📝 Changelog

### Version 1.0.0 (December 2025)
- Initial release
- Core dashboard functionality
- Network analysis implementation
- Fraud detection system
- Export capabilities
- Professional UI design

---

**Built with ❤️ using Streamlit**
