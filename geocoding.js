export async function getCoordinates(city) {
  const params = new URLSearchParams({
    q: city,
    format: 'json',
    limit: '1'
  })

  const response = await fetch(
    `https://nominatim.openstreetmap.org/search?${params}`
  )

  if (!response.ok) {
    throw new Error('Location search failed.')
  }

  const results = await response.json()

  if (!results.length) {
    throw new Error(`Location not found: ${city}`)
  }

  return {
    latitude: Number(results[0].lat),
    longitude: Number(results[0].lon)
  }
}