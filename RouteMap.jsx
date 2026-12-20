import { MapContainer, TileLayer, Polyline, Marker, Popup } from 'react-leaflet'
import L from 'leaflet'

// Fix default marker icons in Vite
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'

const defaultIcon = L.icon({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41]
})

function RouteMap({ geometry }) {
  if (!geometry || geometry.length === 0) {
    return <p>No route coordinates available.</p>
  }

  // Backend geometry is [longitude, latitude]
  const positions = geometry.map(([longitude, latitude]) => [
    latitude,
    longitude
  ])

  return (
    <div className="mt-6 rounded-2xl overflow-hidden border border-white/10">
      <h3 className="bg-[#111f32] text-cyan-300 font-semibold p-4">
        FogSafe Route Map
      </h3>

      <MapContainer
        center={positions[0]}
        zoom={9}
        scrollWheelZoom={true}
        style={{ height: '400px', width: '100%' }}
        bounds={positions}
      >
        <TileLayer
          attribution='&copy; OpenStreetMap contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <Polyline
          positions={positions}
          pathOptions={{
            color: '#22d3ee',
            weight: 5
          }}
        />

        <Marker position={positions[0]} icon={defaultIcon}>
          <Popup>Starting Location</Popup>
        </Marker>

        <Marker
          position={positions[positions.length - 1]}
          icon={defaultIcon}
        >
          <Popup>Destination</Popup>
        </Marker>
      </MapContainer>
    </div>
  )
}

export default RouteMap