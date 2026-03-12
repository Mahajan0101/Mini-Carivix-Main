
export interface AIResponse {
    intent: string;
    entities: any;
    visualization_type: string | null; // Allow null
    chart_columns: string[];
    summary: string;
    json_output: any;
    image_base64: string | null;
    query: string;
}

class AIService {
    async analyzeQuery(query: string): Promise<AIResponse> {
        try {
            const response = await fetch('http://localhost:8000/process/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    query,
                    generate_visualization: true,
                    save_outputs: false
                })
            });
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error: any) {
            console.error('Error calling backend:', error);
            return {
                intent: 'ERROR',
                entities: {},
                visualization_type: null,
                chart_columns: [],
                summary: "Could not connect to the analysis engine API. Please ensure the backend server is running on http://127.0.0.1:8000",
                json_output: { message: error.message },
                image_base64: null,
                query: query
            };
        }
    }

    async predictShoppingPreference(data: any): Promise<any> {
        try {
            const response = await fetch('http://localhost:8000/predict/shopping-preference', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (error) {
            console.error('Error calling prediction endpoint:', error);
            throw error;
        }
    }

    async getMetrics(apiKey: string) {
        // Backend disconnected
        console.log('Mocking metrics for apiKey:', apiKey);
        return {
            message: "Metrics available - backend disconnected."
        };
    }
}

export const aiService = new AIService();
