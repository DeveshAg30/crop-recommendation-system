/**
 * Crop Recommendation System - Frontend JavaScript
 */

class CropRecommendationApp {
    constructor() {
        this.form = document.getElementById('cropForm');
        this.loading = document.getElementById('loading');
        this.resultsSection = document.getElementById('results');
        this.resultsContent = document.getElementById('resultsContent');
        
        this.apiEndpoints = {
            predict: '/api/predict',
            validate: '/api/validate',
            health: '/api/health',
            crops: '/api/crops'
        };

        this.cropEmojis = {
            'rice': '🌾',
            'wheat': '🌾',
            'corn': '🌽',
            'maize': '🌽',
            'cotton': '🌿',
            'sugarcane': '🎋',
            'jute': '🌿',
            'coconut': '🥥',
            'papaya': '🍈',
            'orange': '🍊',
            'apple': '🍎',
            'muskmelon': '🍈',
            'watermelon': '🍉',
            'grapes': '🍇',
            'mango': '🥭',
            'banana': '🍌',
            'pomegranate': '🍎',
            'lentil': '🫘',
            'blackgram': '🫘',
            'mungbean': '🫘',
            'mothbeans': '🫘',
            'pigeonpeas': '🫘',
            'kidneybeans': '🫘',
            'chickpea': '🫘',
            'coffee': '☕'
        };

        this.init();
    }

    init() {
        this.attachEventListeners();
        this.setupNavigation();
        this.checkApiHealth();
    }

    attachEventListeners() {
        // Form submission
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handlePrediction();
        });

        // Button clicks
        document.getElementById('validateBtn').addEventListener('click', () => {
            this.handleValidation();
        });

        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearForm();
        });

        // Input validation on change
        const inputs = this.form.querySelectorAll('input[type="number"]');
        inputs.forEach(input => {
            input.addEventListener('input', () => {
                this.validateInput(input);
            });
        });
    }

    setupNavigation() {
        // Smooth scrolling for navigation links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });

        // Update active navigation link based on scroll position
        window.addEventListener('scroll', () => {
            this.updateActiveNavLink();
        });
    }

    updateActiveNavLink() {
        const sections = document.querySelectorAll('section[id]');
        const navLinks = document.querySelectorAll('.nav-link');
        
        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            if (pageYOffset >= sectionTop - 200) {
                current = section.getAttribute('id');
            }
        });

        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${current}`) {
                link.classList.add('active');
            }
        });
    }

    async checkApiHealth() {
        try {
            const response = await fetch(this.apiEndpoints.health);
            const data = await response.json();
            
            if (data.status === 'healthy') {
                console.log('API is healthy and ready');
            } else {
                this.showToast('API health check failed', 'warning');
            }
        } catch (error) {
            console.error('API health check failed:', error);
            this.showToast('Unable to connect to API', 'error');
        }
    }

    validateInput(input) {
        const value = parseFloat(input.value);
        const name = input.name;
        
        // Remove existing validation classes and messages
        input.classList.remove('error', 'success');
        const existingMessage = input.parentElement.querySelector('.error-message, .success-message');
        if (existingMessage) {
            existingMessage.remove();
        }

        if (input.value === '') {
            return; // Don't validate empty inputs
        }

        // Define validation ranges
        const ranges = {
            'N': { min: 0, max: 200, unit: 'mg/kg' },
            'P': { min: 0, max: 150, unit: 'mg/kg' },
            'K': { min: 0, max: 250, unit: 'mg/kg' },
            'temperature': { min: 0, max: 50, unit: '°C' },
            'humidity': { min: 0, max: 100, unit: '%' },
            'ph': { min: 3, max: 10, unit: '' },
            'rainfall': { min: 0, max: 500, unit: 'mm' }
        };

        const range = ranges[name];
        if (!range) return;

        if (isNaN(value)) {
            this.setInputValidation(input, false, 'Please enter a valid number');
        } else if (value < range.min || value > range.max) {
            this.setInputValidation(input, false, 
                `Value should be between ${range.min} and ${range.max} ${range.unit}`);
        } else {
            this.setInputValidation(input, true, 'Valid input');
        }
    }

    setInputValidation(input, isValid, message) {
        const messageElement = document.createElement('div');
        messageElement.className = isValid ? 'success-message' : 'error-message';
        messageElement.textContent = message;

        input.classList.add(isValid ? 'success' : 'error');
        input.parentElement.appendChild(messageElement);
    }

    async handleValidation() {
        const formData = this.getFormData();
        
        if (!formData) {
            this.showToast('Please fill in all required fields', 'warning');
            return;
        }

        try {
            const response = await fetch(this.apiEndpoints.validate, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (data.success) {
                const validation = data.validation;
                
                if (validation.valid) {
                    this.showToast('All inputs are valid!', 'success');
                } else {
                    let message = 'Validation issues found:';
                    
                    if (validation.missing_fields && validation.missing_fields.length > 0) {
                        message += `\\nMissing: ${validation.missing_fields.join(', ')}`;
                    }
                    
                    if (validation.type_errors && validation.type_errors.length > 0) {
                        message += `\\nInvalid values in: ${validation.type_errors.map(e => e.field).join(', ')}`;
                    }

                    this.showToast(message, 'warning');
                }

                // Show range warnings if any
                if (validation.range_warnings && validation.range_warnings.length > 0) {
                    validation.range_warnings.forEach(warning => {
                        this.showToast(warning.message, 'info');
                    });
                }
            }
        } catch (error) {
            console.error('Validation error:', error);
            this.showToast('Validation request failed', 'error');
        }
    }

    async handlePrediction() {
        const formData = this.getFormData();
        
        if (!formData) {
            this.showToast('Please fill in all required fields', 'warning');
            return;
        }

        // Validate all inputs first
        const inputs = this.form.querySelectorAll('input[type="number"]');
        let hasErrors = false;
        
        inputs.forEach(input => {
            this.validateInput(input);
            if (input.classList.contains('error')) {
                hasErrors = true;
            }
        });

        if (hasErrors) {
            this.showToast('Please fix the validation errors before submitting', 'error');
            return;
        }

        this.showLoading(true);

        try {
            const response = await fetch(this.apiEndpoints.predict, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (data.success) {
                this.displayResults(data.prediction);
                this.scrollToResults();
                this.showToast('Prediction completed successfully!', 'success');
            } else {
                this.showToast(`Prediction failed: ${data.error}`, 'error');
            }
        } catch (error) {
            console.error('Prediction error:', error);
            this.showToast('Failed to get crop recommendation. Please try again.', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    getFormData() {
        const formData = new FormData(this.form);
        const data = {};
        let hasAllFields = true;

        // Required fields
        const requiredFields = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall'];
        
        requiredFields.forEach(field => {
            const value = formData.get(field);
            if (!value || value.trim() === '') {
                hasAllFields = false;
                return;
            }
            data[field] = parseFloat(value);
        });

        return hasAllFields ? data : null;
    }

    displayResults(prediction) {
        const predictedCrop = prediction.predicted_crop;
        const confidence = prediction.confidence;
        const topPredictions = prediction.top_predictions;
        const inputData = prediction.input_data;

        // Get appropriate emoji for the crop
        const cropEmoji = this.getCropEmoji(predictedCrop);

        const resultsHTML = `
            <div class="prediction-result">
                <div class="predicted-crop">
                    <span class="crop-emoji">${cropEmoji}</span>
                    <span>${this.formatCropName(predictedCrop)}</span>
                </div>
                <div class="confidence-score">
                    Confidence: ${(confidence * 100).toFixed(1)}%
                </div>
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidence * 100}%"></div>
                </div>
            </div>

            <div class="top-predictions">
                <h4>Top 3 Recommendations:</h4>
                ${topPredictions.map((pred, index) => `
                    <div class="prediction-item">
                        <span>${index + 1}. ${this.formatCropName(pred.crop)}</span>
                        <span>${(pred.probability * 100).toFixed(1)}%</span>
                    </div>
                `).join('')}
            </div>

            <div class="input-summary">
                <h4>Input Data Summary:</h4>
                <div class="input-grid">
                    <div class="input-item">
                        <span>Nitrogen (N):</span>
                        <span>${inputData.N} mg/kg</span>
                    </div>
                    <div class="input-item">
                        <span>Phosphorus (P):</span>
                        <span>${inputData.P} mg/kg</span>
                    </div>
                    <div class="input-item">
                        <span>Potassium (K):</span>
                        <span>${inputData.K} mg/kg</span>
                    </div>
                    <div class="input-item">
                        <span>Temperature:</span>
                        <span>${inputData.temperature}°C</span>
                    </div>
                    <div class="input-item">
                        <span>Humidity:</span>
                        <span>${inputData.humidity}%</span>
                    </div>
                    <div class="input-item">
                        <span>pH Level:</span>
                        <span>${inputData.ph}</span>
                    </div>
                    <div class="input-item">
                        <span>Rainfall:</span>
                        <span>${inputData.rainfall} mm</span>
                    </div>
                </div>
            </div>
        `;

        this.resultsContent.innerHTML = resultsHTML;
        this.resultsSection.style.display = 'block';
    }

    getCropEmoji(cropName) {
        const normalizedName = cropName.toLowerCase();
        return this.cropEmojis[normalizedName] || '🌱';
    }

    formatCropName(cropName) {
        return cropName.charAt(0).toUpperCase() + cropName.slice(1).toLowerCase();
    }

    scrollToResults() {
        setTimeout(() => {
            this.resultsSection.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }, 300);
    }

    clearForm() {
        this.form.reset();
        this.resultsSection.style.display = 'none';
        
        // Clear validation classes and messages
        const inputs = this.form.querySelectorAll('input');
        inputs.forEach(input => {
            input.classList.remove('error', 'success');
            const messages = input.parentElement.querySelectorAll('.error-message, .success-message');
            messages.forEach(msg => msg.remove());
        });

        this.showToast('Form cleared', 'info');
    }

    showLoading(show) {
        this.loading.style.display = show ? 'flex' : 'none';
        
        // Disable form inputs while loading
        const inputs = this.form.querySelectorAll('input, button');
        inputs.forEach(input => {
            input.disabled = show;
        });
    }

    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;

        const container = document.getElementById('toastContainer');
        container.appendChild(toast);

        // Auto-remove toast after 5 seconds
        setTimeout(() => {
            toast.classList.add('slide-out');
            setTimeout(() => {
                if (container.contains(toast)) {
                    container.removeChild(toast);
                }
            }, 300);
        }, 5000);
    }
}

// Sample data for quick testing
const sampleData = {
    rice: { N: 80, P: 40, K: 40, temperature: 25, humidity: 80, ph: 6.0, rainfall: 200 },
    wheat: { N: 50, P: 30, K: 30, temperature: 20, humidity: 65, ph: 6.5, rainfall: 100 },
    corn: { N: 90, P: 50, K: 50, temperature: 22, humidity: 70, ph: 6.2, rainfall: 150 },
    cotton: { N: 120, P: 60, K: 60, temperature: 28, humidity: 75, ph: 6.8, rainfall: 180 }
};

// Add sample data buttons (for development/testing)
function addSampleDataButtons() {
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
        const formActions = document.querySelector('.form-actions');
        
        Object.keys(sampleData).forEach(crop => {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'btn btn-outline';
            button.textContent = `Sample: ${crop}`;
            button.style.fontSize = '0.8rem';
            button.style.minWidth = '100px';
            
            button.addEventListener('click', () => {
                const data = sampleData[crop];
                Object.keys(data).forEach(key => {
                    const input = document.querySelector(`input[name="${key}"]`);
                    if (input) {
                        input.value = data[key];
                    }
                });
                app.showToast(`Loaded sample data for ${crop}`, 'info');
            });
            
            formActions.appendChild(button);
        });
    }
}

// Initialize the application when DOM is loaded
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new CropRecommendationApp();
    addSampleDataButtons();
});

// Export for potential external use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CropRecommendationApp;
}