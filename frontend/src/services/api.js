import axios from 'axios';

const API_URL = 'http://localhost:8000';

function getMockSampleData() {
  return {
    recommendations: [
      {
        content_id: 1,
        platform: 'Instagram',
        time_slot: 20,
        decision: 'SCHEDULE',
        score: 1.12,
        confidence: 91,
        reason: ['High Instagram activity', 'Creator performs well on Instagram', 'SHORT content boost']
      },
      {
        content_id: 2,
        platform: 'YouTube',
        time_slot: 12,
        decision: 'POST_NOW',
        score: 1.45,
        confidence: 88,
        reason: ['Urgent content', 'Good historical engagement']
      },
      {
        content_id: 3,
        platform: 'Instagram',
        time_slot: 18,
        decision: 'SCHEDULE',
        score: 0.98,
        confidence: 75,
        reason: ['Evening peak hours']
      }
    ],
    metrics: {
      total_recommendations: 3,
      avg_score: 1.18,
      scheduled_percent: 66,
      platform_distribution: {
        Instagram: 66.6,
        YouTube: 33.3
      },
      decision_distribution: {
        SCHEDULE: 66.6,
        POST_NOW: 33.3
      }
    }
  };
}

export const api = {
  async getHealth() {
    try {
      const res = await axios.get(`${API_URL}/health`);
      return res.data;
    } catch (e) {
      console.error('Health check failed', e);
      throw e;
    }
  },

  async getSample() {
    try {
      const res = await axios.get(`${API_URL}/sample`);
      return res.data;
    } catch (e) {
      console.warn('Backend not running or failed, returning mock sample data.');
      return getMockSampleData();
    }
  },

  async predictManual(payload) {
    const formData = new FormData();
    formData.append('creator_id', String(payload.creator_id));
    formData.append('content_type', payload.content_type);
    formData.append('created_timestamp', String(payload.created_timestamp));
    formData.append('time_sensitivity', payload.time_sensitivity);

    try {
      const res = await axios.post(`${API_URL}/predict`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      return res.data;
    } catch (e) {
      console.error('Prediction failed', e);
      throw e;
    }
  },

  async uploadCSV(formData) {
    try {
      const res = await axios.post(`${API_URL}/predict`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      return res.data;
    } catch (e) {
      console.error('Upload failed', e);
      throw e;
    }
  }
};
