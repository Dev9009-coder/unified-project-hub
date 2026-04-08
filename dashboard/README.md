# Universal Data Management Application

A powerful web-based data management system built with HTML, CSS, JavaScript, and Python (Flask). This application allows you to create custom data tables with any field types, manage records, perform analytics, and export data.

## Features

### 🚀 Core Features
- **Dynamic Table Creation**: Create tables with custom schemas and field types
- **Field Types Support**: Text, Number, Date, Boolean, Email, URL, Long Text
- **CRUD Operations**: Add, view, edit, and delete records
- **Search & Filter**: Real-time search across all records
- **Data Export**: Export tables to CSV format
- **Analytics Dashboard**: Basic statistics and insights for your data

### 📊 Analytics
- Total record counts
- Numeric field statistics (mean, sum, min, max, count)
- Categorical field value distributions
- Data overview and insights

### 🎨 User Interface
- Modern, responsive design
- Intuitive sidebar navigation
- Modal-based forms
- Real-time notifications
- Mobile-friendly interface

## Technology Stack

### Backend
- **Python 3.8+**
- **Flask**: Web framework
- **Flask-CORS**: Cross-origin resource sharing
- **Pandas**: Data analysis and CSV export

### Frontend
- **HTML5**: Structure and semantics
- **CSS3**: Modern styling with CSS Grid and Flexbox
- **JavaScript (ES6+)**: Dynamic functionality and API calls
- **Font Awesome**: Icons

## Project Structure

```
dashboard/
├── app.py                 # Flask backend application
├── requirements.txt       # Python dependencies
├── data_storage.json     # JSON database (auto-created)
├── templates/
│   └── index.html        # Main HTML template
└── static/
    ├── css/
    │   └── style.css     # Application styles
    └── js/
        └── app.js        # Frontend JavaScript
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Python Dependencies
```bash
# Navigate to the project directory
cd d:\dashboard

# Install required packages
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
# Start the Flask development server
python app.py
```

### Step 3: Access the Application
Open your web browser and navigate to:
```
http://localhost:5000
```

## Usage Guide

### Creating Your First Table

1. **Click "Create Table"** in the header
2. **Enter Table Name**: Give your table a descriptive name
3. **Define Fields**: 
   - Add field names and select appropriate types
   - Use the "Add Field" button to add more fields
   - Remove unwanted fields with the trash icon
4. **Click "Create Table"** to save

### Supported Field Types

| Type | Description | Example |
|------|-------------|---------|
| Text | Short text strings | Names, titles, categories |
| Number | Numeric values | Age, price, quantity |
| Date | Date values | Birth date, created date |
| Boolean | Yes/No values | Active, completed, verified |
| Email | Email addresses | user@example.com |
| URL | Web addresses | https://example.com |
| Long Text | Multi-line text | Descriptions, comments |

### Managing Records

#### Adding Records
1. Select a table from the sidebar
2. Click "Add Record"
3. Fill in all required fields
4. Click "Save Record"

#### Editing Records
1. In the table view, click the edit icon (pencil)
2. Modify the fields as needed
3. Click "Update Record"

#### Deleting Records
1. Click the delete icon (trash can)
2. Confirm the deletion in the popup

### Search and Filter
- Use the search bar above the table
- Type any text to filter records in real-time
- Click "Clear" to reset the filter

### Analytics
1. Select a table and click "Analytics"
2. View:
   - Total record count
   - Numeric field statistics
   - Categorical field distributions

### Data Export
1. Select a table
2. Click "Export" button
3. CSV file will be downloaded automatically

## API Endpoints

The application provides a RESTful API:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tables` | List all tables |
| POST | `/api/table/{name}` | Create new table |
| GET | `/api/table/{name}` | Get table data |
| POST | `/api/table/{name}/records` | Add record |
| PUT | `/api/table/{name}/records/{id}` | Update record |
| DELETE | `/api/table/{name}/records/{id}` | Delete record |
| GET | `/api/table/{name}/export` | Export table as CSV |
| GET | `/api/analytics/{name}` | Get table analytics |

## Data Storage

- Data is stored in `data_storage.json`
- Automatic backup on every change
- JSON format for easy inspection and backup

## Customization

### Adding New Field Types
1. Update the field type options in `templates/index.html`
2. Add handling in `static/js/app.js` `createFormInput()` method
3. Update server-side validation if needed

### Styling Changes
- Modify `static/css/style.css`
- CSS variables are defined at the top for easy theming
- Responsive breakpoints are included

### Adding Features
- Backend: Add new routes in `app.py`
- Frontend: Extend the `DataManager` class in `app.js`

## Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# Change port in app.py from 5000 to another port
app.run(debug=True, port=5001)
```

**Missing Dependencies**
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

**CORS Issues**
- Flask-CORS is configured to allow all origins in development
- For production, configure specific origins

**Data Loss**
- Backup `data_storage.json` regularly
- The file is created automatically on first table creation

## Production Deployment

For production deployment:

1. **Set Flask to production mode**:
   ```python
   app.run(debug=False, host='0.0.0.0', port=5000)
   ```

2. **Use a production WSGI server** (Gunicorn, uWSGI)
3. **Configure proper CORS settings**
4. **Set up database backup strategy**
5. **Configure reverse proxy** (Nginx)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the code comments
3. Create an issue with detailed information

---

**Happy Data Managing! 🚀**