# Wesco Medicaid Chatbot

A Flask-based web application that provides a chatbot interface for Medicaid documentation assistance using RAG (Retrieval-Augmented Generation) technology.

## Features

- 🔐 **Active Directory Authentication** - Secure login with AD credentials
- 🤖 **RAG-powered Chatbot** - AI-powered responses using LangChain and OpenAI
- 📄 **PDF Processing** - Upload and process PDF documents for context
- 📋 **Search History** - Track and review previous conversations
- 🎨 **Modern UI** - Clean, responsive web interface
- 🔒 **Session Management** - Secure user sessions with Flask-Login

## Prerequisites

- Python 3.8 or higher
- Active Directory server (optional - development mode available)
- OpenAI API key (for RAG functionality)

## Quick Start

### 1. Clone or Download the Project

```bash
git clone <repository-url>
cd WescoChatbot
```

### 2. Install Dependencies

**Option A: Automatic Installation (Recommended)**
```bash
python install_dependencies.py
```

**Option B: Manual Installation**
```bash
pip install -r requirements.txt
```

### 3. Set Up Environment

```bash
python setup_env.py
```

This creates a `.env` file with default settings. Edit the file to configure:
- OpenAI API key
- Active Directory settings (if using AD authentication)

### 4. Test Installation

```bash
python test_installation.py
```

### 5. Run the Application

```bash
python run.py
```

The application will be available at: http://localhost:5000

## Configuration

### Environment Variables (.env file)

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here

# Active Directory Configuration
AD_SERVER=ldap://your-domain-controller.com
AD_DOMAIN=Wesco.local
AD_BASE_DN=DC=Wesco,DC=local
AD_USER_DN=OU=SBSUsers,OU=Users,OU=MyBusiness,DC=Wesco,DC=local

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Optional: Specific groups that are allowed to access the application
AD_ALLOWED_GROUPS=
```

### Development Mode

For development and testing, the application includes a development authentication mode:

- **Username**: `admin`
- **Password**: `admin`

This mode is automatically activated when AD_SERVER is set to the default value.

## Usage

### 1. Login

1. Navigate to http://localhost:5000
2. Enter your credentials:
   - **Development mode**: admin/admin
   - **Production mode**: Your AD credentials

### 2. Using the Chatbot

1. **Ask Questions**: Type your question in the chat interface
2. **Upload PDFs**: Optionally upload PDF documents for context
3. **View History**: Check the sidebar for previous conversations
4. **Clear History**: Use the trash icon to clear search history

### 3. Features

- **RAG Responses**: The chatbot uses your uploaded documents and knowledge base
- **PDF Processing**: Upload PDFs to provide context for responses
- **Session Management**: Your session persists until you logout
- **User Information**: View your AD profile information in the sidebar

## Project Structure

```
WescoChatbot/
├── src/
│   ├── app.py              # Main Flask application
│   ├── auth.py             # Active Directory authentication
│   ├── rag_app.py          # RAG functionality
│   ├── ingest.py           # Document ingestion
│   └── templates/
│       ├── index.html      # Main chat interface
│       └── login.html      # Login page
├── Data/                   # Document storage
├── db/                     # Vector database
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── run.py                 # Application launcher
├── install_dependencies.py # Installation script
├── setup_env.py           # Environment setup
└── test_installation.py   # Installation verification
```

## Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   python install_dependencies.py
   ```

2. **Configuration Issues**
   ```bash
   python setup_env.py
   python test_installation.py
   ```

3. **AD Connection Issues**
   - Check your AD server settings in `.env`
   - Verify network connectivity to AD server
   - Use development mode for testing

4. **OpenAI API Issues**
   - Verify your API key in `.env`
   - Check API key permissions and quota

### Logs

Check the console output for detailed error messages. The application runs in debug mode by default.

## Development

### Adding New Features

1. **New Routes**: Add to `src/app.py`
2. **Authentication**: Modify `src/auth.py`
3. **RAG Logic**: Update `src/rag_app.py`
4. **UI Changes**: Edit templates in `src/templates/`

### Testing

```bash
python test_installation.py
```

### Deployment

For production deployment:

1. Set `SECRET_KEY` to a secure random string
2. Configure proper AD settings
3. Set `FLASK_ENV=production`
4. Use a production WSGI server (e.g., Gunicorn)
5. Configure HTTPS

## Security Considerations

- Change the default `SECRET_KEY` in production
- Configure proper AD security groups
- Use HTTPS in production
- Regularly update dependencies
- Monitor application logs

## Support

For issues and questions:

1. Check the troubleshooting section
2. Run `python test_installation.py` for diagnostics
3. Review console logs for error messages
4. Ensure all prerequisites are met

## License

This project is proprietary software for Wesco use only.

---

**Note**: This application is designed for internal use at Wesco. Ensure compliance with your organization's security policies and data handling requirements. 