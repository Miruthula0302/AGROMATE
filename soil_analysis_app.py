from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import pdfplumber
import os
import re
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Demo users for authentication
DEMO_USERS = {
    'farmer@demo.com': {'password': 'password123', 'name': 'Raj Kumar'},
    'admin@demo.com': {'password': 'password123', 'name': 'Priya Singh'},
    'agency@demo.com': {'password': 'password123', 'name': 'Suresh Reddy'},
    'farmer.tamil@demo.com': {'password': 'password123', 'name': 'Murugan Pillai'}
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'

@app.before_request
def require_login():
    """Ensure user is logged in for protected routes"""
    if request.endpoint and request.endpoint not in ['login', 'static'] and not session.get('logged_in'):
        return redirect(url_for('login'))

@app.route('/')
def home():
    """Home page with two main options"""
    return render_template('home.html', user_name=session.get('user_name', 'User'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Simple login authentication"""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        if email in DEMO_USERS and DEMO_USERS[email]['password'] == password:
            session['logged_in'] = True
            session['user_email'] = email
            session['user_name'] = DEMO_USERS[email]['name']
            flash('Successfully logged in!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials. Try demo accounts.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/upload')
def upload_page():
    """PDF upload page"""
    return render_template('upload.html')

@app.route('/manual')
def manual_page():
    """Manual assessment form page"""
    return render_template('manual.html')

@app.route('/process_pdf', methods=['POST'])
def process_pdf():
    """Process uploaded PDF and extract soil data"""
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('upload_page'))
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('upload_page'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Extract soil data from PDF
            soil_data = extract_soil_data_from_pdf(filepath)
            
            # Generate crop recommendations
            recommendations = generate_pdf_recommendations(soil_data)
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return render_template('results.html', 
                                 analysis_type='PDF Analysis',
                                 soil_data=soil_data,
                                 recommendations=recommendations)
            
        except Exception as e:
            flash(f'Error processing PDF: {str(e)}', 'error')
            if os.path.exists(filepath):
                os.remove(filepath)
            return redirect(url_for('upload_page'))
    
    flash('Invalid file type. Please upload a PDF file.', 'error')
    return redirect(url_for('upload_page'))

@app.route('/process_manual', methods=['POST'])
def process_manual():
    """Process manual soil assessment"""
    try:
        # Get form data
        soil_color = request.form.get('soil_color')
        soil_texture = request.form.get('soil_texture')
        drainage = request.form.get('drainage')
        organic_matter = request.form.get('organic_matter')
        ph_estimate = request.form.get('ph_estimate')
        
        # Create soil data dictionary
        soil_data = {
            'color': soil_color,
            'texture': soil_texture,
            'drainage': drainage,
            'organic_matter': organic_matter,
            'ph_estimate': ph_estimate
        }
        
        # Generate crop recommendations
        recommendations = generate_manual_recommendations(soil_data)
        
        return render_template('results.html',
                             analysis_type='Manual Assessment',
                             soil_data=soil_data,
                             recommendations=recommendations)
        
    except Exception as e:
        flash(f'Error processing manual assessment: {str(e)}', 'error')
        return redirect(url_for('manual_page'))

def extract_soil_data_from_pdf(filepath):
    """Extract soil parameters from PDF using pdfplumber"""
    soil_data = {
        'ph': None,
        'nitrogen': None,
        'phosphorus': None,
        'potassium': None,
        'organic_matter': None
    }
    
    with pdfplumber.open(filepath) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
    
    # Extract pH value
    ph_patterns = [
        r'pH[:\s]*([0-9]+\.?[0-9]*)',
        r'pH\s*=\s*([0-9]+\.?[0-9]*)',
        r'acidity[:\s]*([0-9]+\.?[0-9]*)',
    ]
    
    for pattern in ph_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            soil_data['ph'] = float(match.group(1))
            break
    
    # Extract Nitrogen (N)
    n_patterns = [
        r'nitrogen[:\s]*([0-9]+\.?[0-9]*)',
        r'N[:\s]*([0-9]+\.?[0-9]*)\s*(?:ppm|mg/kg|%)',
        r'Total\s*N[:\s]*([0-9]+\.?[0-9]*)',
    ]
    
    for pattern in n_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            soil_data['nitrogen'] = float(match.group(1))
            break
    
    # Extract Phosphorus (P)
    p_patterns = [
        r'phosphorus[:\s]*([0-9]+\.?[0-9]*)',
        r'P[:\s]*([0-9]+\.?[0-9]*)\s*(?:ppm|mg/kg|%)',
        r'Available\s*P[:\s]*([0-9]+\.?[0-9]*)',
    ]
    
    for pattern in p_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            soil_data['phosphorus'] = float(match.group(1))
            break
    
    # Extract Potassium (K)
    k_patterns = [
        r'potassium[:\s]*([0-9]+\.?[0-9]*)',
        r'K[:\s]*([0-9]+\.?[0-9]*)\s*(?:ppm|mg/kg|%)',
        r'Available\s*K[:\s]*([0-9]+\.?[0-9]*)',
    ]
    
    for pattern in k_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            soil_data['potassium'] = float(match.group(1))
            break
    
    # Extract Organic Matter
    om_patterns = [
        r'organic\s*matter[:\s]*([0-9]+\.?[0-9]*)',
        r'OM[:\s]*([0-9]+\.?[0-9]*)\s*%',
        r'organic\s*carbon[:\s]*([0-9]+\.?[0-9]*)',
    ]
    
    for pattern in om_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            soil_data['organic_matter'] = float(match.group(1))
            break
    
    return soil_data

def generate_pdf_recommendations(soil_data):
    """Generate comprehensive crop recommendations based on extracted PDF data"""
    recommendations = []
    
    ph = soil_data.get('ph')
    nitrogen = soil_data.get('nitrogen')
    phosphorus = soil_data.get('phosphorus')
    potassium = soil_data.get('potassium')
    organic_matter = soil_data.get('organic_matter')
    
    # Comprehensive rule-based recommendations for major crops
    if ph:
        # Wheat recommendations
        if 6.0 <= ph <= 7.5:
            suitability = 'Excellent' if 6.5 <= ph <= 7.0 else 'Good'
            yield_estimate = 'High (4-6 tons/hectare)' if ph >= 6.5 else 'Moderate (3-4 tons/hectare)'
            recommendations.append({
                'crop': 'Wheat',
                'suitability': suitability,
                'reason': f'Optimal pH ({ph}) for wheat cultivation',
                'recommendations': [
                    'Apply nitrogen fertilizer if N < 50 ppm' if nitrogen and nitrogen < 50 else 'Maintain current nitrogen levels',
                    'Monitor moisture during grain filling stage',
                    'Consider phosphorus supplementation if P < 20 ppm' if phosphorus and phosphorus < 20 else 'Phosphorus levels adequate'
                ],
                'expectedYield': yield_estimate,
                'plantingWindow': 'October-December (Rabi season)',
                'harvestWindow': 'March-May'
            })
        
        # Rice recommendations    
        if 5.5 <= ph <= 6.5:
            yield_estimate = 'High (4-6 tons/hectare)' if 5.8 <= ph <= 6.2 else 'Moderate (3-4 tons/hectare)'
            recommendations.append({
                'crop': 'Rice',
                'suitability': 'Excellent' if 5.8 <= ph <= 6.2 else 'Good',
                'reason': f'Suitable pH ({ph}) for rice cultivation',
                'recommendations': [
                    'Ensure proper water management and puddling',
                    'Apply potassium fertilizer if K < 150 ppm' if potassium and potassium < 150 else 'Potassium levels good',
                    'Monitor for blast and brown spot diseases'
                ],
                'expectedYield': yield_estimate,
                'plantingWindow': 'June-July (Kharif) or January-February (Summer)',
                'harvestWindow': 'October-November or May-June'
            })
        
        # Maize recommendations
        if 6.0 <= ph <= 7.0:
            suitability = 'Excellent' if nitrogen and nitrogen >= 60 else 'Good'
            yield_estimate = 'High (6-8 tons/hectare)' if nitrogen and nitrogen >= 60 else 'Moderate (4-6 tons/hectare)'
            recommendations.append({
                'crop': 'Maize',
                'suitability': suitability,
                'reason': f'Good pH ({ph}) and suitable nutrient levels for maize',
                'recommendations': [
                    'Regular nitrogen application during growth stages',
                    'Ensure adequate potassium for kernel development',
                    'Monitor for fall armyworm and stem borer'
                ],
                'expectedYield': yield_estimate,
                'plantingWindow': 'June-July (Kharif) or October-November (Rabi)',
                'harvestWindow': 'September-October or February-March'
            })
        
        # Cotton recommendations
        if 5.8 <= ph <= 8.0:
            recommendations.append({
                'crop': 'Cotton',
                'suitability': 'Good' if 6.0 <= ph <= 7.5 else 'Moderate',
                'reason': f'pH ({ph}) suitable for cotton cultivation',
                'recommendations': [
                    'Ensure good drainage to prevent waterlogging',
                    'Regular pest monitoring for bollworm',
                    'Apply balanced NPK fertilization'
                ],
                'expectedYield': 'Moderate to High (15-25 quintals/hectare)',
                'plantingWindow': 'April-June',
                'harvestWindow': 'October-January'
            })
        
        # Sugarcane recommendations
        if 6.0 <= ph <= 7.5:
            recommendations.append({
                'crop': 'Sugarcane',
                'suitability': 'Good',
                'reason': f'pH ({ph}) suitable for long-term sugarcane cultivation',
                'recommendations': [
                    'Long-term crop requiring 12-18 months',
                    'Ensure adequate irrigation throughout growing period',
                    'Regular fertilization with high potassium content'
                ],
                'expectedYield': 'High (60-80 tons/hectare)',
                'plantingWindow': 'February-April or October-December',
                'harvestWindow': '12-18 months after planting'
            })
    
    # Legume recommendations for nitrogen-deficient soils
    if nitrogen and nitrogen < 40:
        recommendations.append({
            'crop': 'Legumes (Soybean/Groundnut)',
            'suitability': 'Excellent',
            'reason': f'Low nitrogen ({nitrogen} ppm) - legumes can fix atmospheric nitrogen',
            'recommendations': [
                'Nitrogen-fixing crops will improve soil fertility',
                'Inoculate seeds with rhizobia bacteria',
                'Follow with high-nitrogen demanding crops next season'
            ],
            'expectedYield': 'Moderate (2-3 tons/hectare) + soil improvement benefit',
            'plantingWindow': 'June-July',
            'harvestWindow': 'October-November'
        })
    
    # High organic matter recommendations
    if organic_matter and organic_matter >= 3.0:
        recommendations.append({
            'crop': 'Vegetables (Mixed)',
            'suitability': 'Excellent',
            'reason': f'High organic matter ({organic_matter}%) supports intensive cultivation',
            'recommendations': [
                'Excellent soil health for diverse vegetables',
                'Multiple cropping seasons possible',
                'Maintain organic matter through composting'
            ],
            'expectedYield': 'High (varies by vegetable type)',
            'plantingWindow': 'Year-round with proper planning',
            'harvestWindow': 'Multiple harvests possible'
        })
    
    # Default recommendation if no specific matches
    if not recommendations:
        recommendations.append({
            'crop': 'Mixed Farming System',
            'suitability': 'Moderate',
            'reason': 'Based on available soil data, diversified approach recommended',
            'recommendations': [
                'Conduct detailed soil testing for specific nutrients',
                'Try small plots of different crops to test suitability',
                'Implement soil improvement practices'
            ],
            'expectedYield': 'Variable depending on crop selection and management',
            'plantingWindow': 'Season-specific based on crop choice',
            'harvestWindow': 'Varies by selected crops'
        })
    
    return recommendations

def generate_manual_recommendations(soil_data):
    """Generate comprehensive crop recommendations based on manual assessment"""
    recommendations = []
    
    color = soil_data.get('color', '').lower()
    texture = soil_data.get('texture', '').lower()
    drainage = soil_data.get('drainage', '').lower()
    organic_matter = soil_data.get('organic_matter', '').lower()
    ph_estimate = soil_data.get('ph_estimate', '').lower()
    
    # Sandy soil recommendations
    if 'sandy' in texture:
        recommendations.append({
            'crop': 'Groundnut',
            'suitability': 'Excellent',
            'reason': 'Sandy soil provides excellent drainage for groundnut cultivation',
            'recommendations': [
                'Regular irrigation during pod development',
                'Add organic matter to improve water retention',
                'Monitor for leaf spot and rust diseases'
            ],
            'expectedYield': 'Good (2-3 tons/hectare)',
            'plantingWindow': 'June-July (Kharif) or January-February (Summer)',
            'harvestWindow': 'October-November or April-May'
        })
        
        recommendations.append({
            'crop': 'Pearl Millet',
            'suitability': 'Good',
            'reason': 'Drought-tolerant crop ideal for sandy soils in arid regions',
            'recommendations': [
                'Minimal water requirement makes it climate-resilient',
                'Good for arid and semi-arid regions',
                'Plant during optimal rainfall period'
            ],
            'expectedYield': 'Moderate (1-2 tons/hectare)',
            'plantingWindow': 'June-July',
            'harvestWindow': 'October-November'
        })
        
        recommendations.append({
            'crop': 'Watermelon',
            'suitability': 'Good',
            'reason': 'Sandy loam with good drainage perfect for watermelon',
            'recommendations': [
                'Excellent drainage prevents root rot',
                'Requires regular irrigation and mulching',
                'Plant in raised beds for better drainage'
            ],
            'expectedYield': 'High (20-30 tons/hectare)',
            'plantingWindow': 'February-March',
            'harvestWindow': 'May-June'
        })
    
    # Clay soil recommendations
    if 'clay' in texture:
        recommendations.append({
            'crop': 'Rice',
            'suitability': 'Excellent',
            'reason': 'Clay soil retains water exceptionally well for rice cultivation',
            'recommendations': [
                'Excellent water retention for flooded cultivation',
                'Consider puddling for better water management',
                'Monitor for proper drainage during maturity'
            ],
            'expectedYield': 'High (4-6 tons/hectare)',
            'plantingWindow': 'June-July (Kharif)',
            'harvestWindow': 'October-November'
        })
        
        if drainage != 'poor':
            recommendations.append({
                'crop': 'Sugarcane',
                'suitability': 'Good',
                'reason': 'Clay soil provides excellent nutrient retention for long-term crops',
                'recommendations': [
                    'Long-term crop suitable for clay soils',
                    'Ensure proper drainage to prevent waterlogging',
                    'Regular fertilization throughout growing season'
                ],
                'expectedYield': 'High (60-80 tons/hectare)',
                'plantingWindow': 'February-April or October-December',
                'harvestWindow': '12-18 months after planting'
            })
        
        recommendations.append({
            'crop': 'Cotton',
            'suitability': 'Good' if drainage != 'poor' else 'Moderate',
            'reason': 'Clay soil supports cotton with proper drainage management',
            'recommendations': [
                'Ensure adequate drainage during monsoon',
                'Deep plowing to improve soil structure',
                'Monitor for bollworm and other pests'
            ],
            'expectedYield': 'Moderate to High (15-25 quintals/hectare)',
            'plantingWindow': 'April-June',
            'harvestWindow': 'October-January'
        })
    
    # Loam soil recommendations (most versatile)
    if 'loam' in texture:
        recommendations.extend([
            {
                'crop': 'Wheat',
                'suitability': 'Excellent',
                'reason': 'Loam soil provides ideal balance for wheat cultivation',
                'recommendations': [
                    'Balanced water and nutrient retention',
                    'Good drainage prevents root diseases',
                    'Apply balanced NPK fertilization'
                ],
                'expectedYield': 'High (4-6 tons/hectare)',
                'plantingWindow': 'November-December',
                'harvestWindow': 'March-April'
            },
            {
                'crop': 'Maize',
                'suitability': 'Excellent',
                'reason': 'Loam provides optimal growing conditions for high-yield maize',
                'recommendations': [
                    'High yield potential with proper management',
                    'Regular nitrogen application during growth',
                    'Monitor for optimal plant population'
                ],
                'expectedYield': 'High (6-8 tons/hectare)',
                'plantingWindow': 'June-July (Kharif) or November (Rabi)',
                'harvestWindow': 'October or March-April'
            },
            {
                'crop': 'Soybean',
                'suitability': 'Excellent',
                'reason': 'Loam soil perfect for nitrogen-fixing soybean',
                'recommendations': [
                    'Improves soil fertility through nitrogen fixation',
                    'Good rotation crop for cereals',
                    'Inoculate seeds with rhizobia'
                ],
                'expectedYield': 'Good (2-3 tons/hectare)',
                'plantingWindow': 'June-July',
                'harvestWindow': 'October-November'
            }
        ])
    
    # High organic matter recommendations
    if 'high' in organic_matter or 'very high' in organic_matter:
        recommendations.append({
            'crop': 'Vegetables (Mixed)',
            'suitability': 'Excellent',
            'reason': 'High organic matter supports intensive vegetable cultivation',
            'recommendations': [
                'Excellent soil health for diverse vegetables',
                'Multiple cropping seasons possible',
                'Maintain organic matter through composting'
            ],
            'expectedYield': 'High (varies by vegetable type)',
            'plantingWindow': 'Year-round with proper planning',
            'harvestWindow': 'Multiple harvests throughout year'
        })
    
    # Dark soil color recommendations (usually fertile)
    if 'black' in color or 'dark' in color:
        recommendations.append({
            'crop': 'Cotton (Black Soil Special)',
            'suitability': 'Excellent',
            'reason': 'Black soil (Regur) is traditionally excellent for cotton',
            'recommendations': [
                'Classic black cotton soil provides optimal conditions',
                'Good moisture retention during dry periods',
                'Traditional crop for black soil regions'
            ],
            'expectedYield': 'High (20-30 quintals/hectare)',
            'plantingWindow': 'April-June',
            'harvestWindow': 'October-January'
        })
    
    # Drainage-specific recommendations
    if 'poor' in drainage:
        recommendations.append({
            'crop': 'Rice (Lowland)',
            'suitability': 'Excellent',
            'reason': 'Poor drainage ideal for lowland rice cultivation',
            'recommendations': [
                'Perfect for traditional flooded rice cultivation',
                'Consider drainage improvement for crop diversification',
                'Monitor water levels during growing season'
            ],
            'expectedYield': 'High (4-5 tons/hectare)',
            'plantingWindow': 'June-July',
            'harvestWindow': 'October-November'
        })
    
    if 'excellent' in drainage:
        recommendations.append({
            'crop': 'Fruits (Orchard)',
            'suitability': 'Good',
            'reason': 'Excellent drainage prevents root rot in fruit trees',
            'recommendations': [
                'Good drainage essential for fruit tree health',
                'Consider drip irrigation for water efficiency',
                'Plan for long-term orchard management'
            ],
            'expectedYield': 'High (varies by fruit type)',
            'plantingWindow': 'Season-specific for each fruit',
            'harvestWindow': 'Multiple seasons depending on fruit type'
        })
    
    # pH-specific recommendations
    if 'neutral' in ph_estimate:
        recommendations.append({
            'crop': 'Universal Crops',
            'suitability': 'Excellent',
            'reason': 'Neutral pH supports wide variety of crops',
            'recommendations': [
                'Optimal pH for most agricultural crops',
                'Consider crop rotation for soil health',
                'Maintain pH through balanced fertilization'
            ],
            'expectedYield': 'High (depends on selected crops)',
            'plantingWindow': 'Season-appropriate for chosen crops',
            'harvestWindow': 'Based on crop selection'
        })
    
    # Default comprehensive recommendation
    if not recommendations:
        recommendations.append({
            'crop': 'Diversified Farming System',
            'suitability': 'Moderate',
            'reason': 'Based on current soil assessment, mixed approach recommended',
            'recommendations': [
                'Start with soil testing for detailed nutrient analysis',
                'Try small plots of different crops to test suitability',
                'Implement organic matter improvement practices',
                'Consider consulting local agricultural extension services'
            ],
            'expectedYield': 'Variable depending on crop selection and management',
            'plantingWindow': 'Season-specific based on crop choice',
            'harvestWindow': 'Varies by selected crops'
        })
    
    return recommendations

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)