document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('prediction-form');
    const resultContainer = document.getElementById('result');
    const predictedDiseaseElement = document.getElementById('predicted-disease');
    const confidenceElement = document.getElementById('confidence');
    const adviceElement = document.getElementById('advice');
    const newPredictionButton = document.getElementById('new-prediction');
    const loadingElement = document.createElement('div');
    loadingElement.className = 'loading';
    loadingElement.innerHTML = '<div class="spinner"></div><p>Processing...</p>';

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        
        // Show loading indicator
        form.parentNode.appendChild(loadingElement);
        form.style.display = 'none';
        
        // Get form data
        const formData = new FormData(form);
        const data = {};
        
        // Process form fields with proper capitalization for backend
        const fieldMapping = {
            'age': 'Age',
            'sex': 'Sex',
            'breed': 'Breed',
            'weight': 'Weight',
            'neutered': 'Neutered',
            'vaccination_status': 'Vaccination_Status',
            'previous_medical_history': 'Previous_Medical_History',
            'environmental_exposure': 'Environmental_Exposure',
            'current_medications': 'Current_Medications'
        };
        
        // Add form fields to data object
        for (const [key, value] of formData.entries()) {
            if (fieldMapping[key]) {
                // Convert numeric fields to numbers
                if (key === 'age' || key === 'weight') {
                    data[fieldMapping[key]] = parseFloat(value);
                } else {
                    data[fieldMapping[key]] = value;
                }
            }
        }
        
        // Process checkboxes (set to 0 if not checked)
        const symptoms = [
            ['vomiting', 'Vomiting'], 
            ['lethargy', 'Lethargy'], 
            ['loss_of_appetite', 'Loss_of_Appetite'], 
            ['sneezing', 'Sneezing'], 
            ['coughing', 'Coughing'],
            ['increased_thirst', 'Increased_Thirst'], 
            ['frequent_urination', 'Frequent_Urination'], 
            ['diarrhea', 'Diarrhea'], 
            ['skin_lesions', 'Skin_Lesions'], 
            ['abnormal_grooming', 'Abnormal_Grooming']
        ];
        
        symptoms.forEach(([formKey, dataKey]) => {
            data[dataKey] = formData.has(formKey) ? 1 : 0;
        });

        console.log('Sending data to API:', data);
        
        // Send data to backend
        fetch('http://localhost:5000/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! Status: ${response.status}`);
            }
            return response.json();
        })
        .then(result => {
            // Remove loading indicator
            if (loadingElement.parentNode) {
                loadingElement.parentNode.removeChild(loadingElement);
            }
            
            // Display result
            predictedDiseaseElement.textContent = result.predicted_disease || result.disease || 'Error';
            confidenceElement.textContent = result.confidence || 'Unknown';
            adviceElement.textContent = result.advice || 'There was an error processing your request. Please try again.';
            resultContainer.classList.remove('hidden');
            
            // Log the response for debugging
            console.log('API Response:', result);
        })
        .catch(error => {
            // Remove loading indicator
            if (loadingElement.parentNode) {
                loadingElement.parentNode.removeChild(loadingElement);
            }
            
            // Display error
            predictedDiseaseElement.textContent = 'Error';
            adviceElement.textContent = 'There was an error processing your request. Please try again.';
            resultContainer.classList.remove('hidden');
            
            console.error('Error:', error);
        });
    });

    // New prediction button handler
    newPredictionButton.addEventListener('click', function() {
        resultContainer.classList.add('hidden');
        form.reset();
        form.style.display = 'block';
    });
});