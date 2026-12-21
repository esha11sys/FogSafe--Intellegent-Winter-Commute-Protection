const API_BASE_URL = 'http://127.0.0.1:8000'

export async function analyzeRoute(routeData) {
  const response = await fetch(
    `${API_BASE_URL}/api/route-risk`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(routeData)
    }
  )

  const data = await response.json()

  if (!response.ok) {
    throw new Error(
      data.detail || 'Unable to analyze route.'
    )
  }

  return data
}