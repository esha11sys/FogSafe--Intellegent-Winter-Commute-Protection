
import { useState } from 'react'
import RouteMap from './RouteMap'
import 'leaflet/dist/leaflet.css'
import {
  CloudFog,
  MapPin,
  Navigation,
  ShieldCheck,
  Cloud,
  Wind,
  Eye,
  Thermometer,
  AlertTriangle,
  ArrowRight
} from 'lucide-react'

function App() {
  const [origin, setOrigin] = useState('')
  const [destination, setDestination] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  async function analyzeRoute(event) {
    event.preventDefault()

    setError('')
    setResult(null)
    setLoading(true)

    try {
      if (!origin.trim() || !destination.trim()) {
        throw new Error('Please enter both locations.')
      }

      const { analyzeRoute: fetchRoute } =
        await import('./services/api.js')
      const { getCoordinates } = await import('./services/geocoding.js')

      const originCoordinates = await getCoordinates(origin)
      const destinationCoordinates = await getCoordinates(destination)
      const routeData = {
        origin_latitude: originCoordinates.latitude,
        origin_longitude: originCoordinates.longitude,
        destination_latitude: destinationCoordinates.latitude,
        destination_longitude: destinationCoordinates.longitude
      }

      const data = await fetchRoute(routeData)

      setResult(data)

    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#08111f] text-white">

      {/* Navbar */}
      <nav className="border-b border-white/10 bg-[#0b1728]">
        <div className="max-w-7xl mx-auto px-6 py-5 flex justify-between items-center">

          <div className="flex items-center gap-3">
            <div className="bg-cyan-400/15 p-2 rounded-xl">
              <CloudFog className="text-cyan-300" size={28} />
            </div>

            <div>
              <h1 className="text-xl font-bold tracking-wide">
                FogSafe
              </h1>
              <p className="text-xs text-slate-400">
                Intelligent Winter Commute Protection
              </p>
            </div>
          </div>

          <div className="hidden md:flex items-center gap-8 text-sm text-slate-300">
            <a href="#dashboard" className="hover:text-cyan-300">
              Dashboard
            </a>
            <a href="#how-it-works" className="hover:text-cyan-300">
              How it works
            </a>
            <span className="flex items-center gap-2 text-emerald-400">
              <span className="w-2 h-2 bg-emerald-400 rounded-full" />
              Prototype
            </span>
          </div>

        </div>
      </nav>

      <main id="dashboard" className="max-w-7xl mx-auto px-6 py-12">

        {/* Hero Section */}
        <section className="mb-12">
          <div className="inline-flex items-center gap-2 bg-cyan-400/10 text-cyan-300 px-4 py-2 rounded-full text-sm mb-5">
            <ShieldCheck size={16} />
            Winter journey intelligence
          </div>

          <h2 className="text-4xl md:text-5xl font-bold leading-tight max-w-3xl">
            Every journey deserves
            <span className="text-cyan-300">
              {' '}safer visibility.
            </span>
          </h2>

          <p className="text-slate-400 mt-5 max-w-2xl leading-7">
            Analyze weather conditions along your driving route.
            Identify potentially hazardous conditions before
            beginning your journey.
          </p>
        </section>

        {/* Dashboard */}
        <section className="grid lg:grid-cols-3 gap-6">

          {/* Journey Form and Results */}
          <div className="lg:col-span-2 bg-[#111f32] border border-white/10 rounded-3xl p-7">

            <div className="flex items-center gap-3 mb-7">
              <Navigation className="text-cyan-300" />

              <div>
                <h3 className="text-xl font-semibold">
                  Plan your journey
                </h3>
                <p className="text-sm text-slate-400">
                  Enter your starting point and destination.
                </p>
              </div>
            </div>

            <form onSubmit={analyzeRoute} className="space-y-5">

              {/* Origin */}
              <div>
                <label className="text-sm text-slate-300 block mb-2">
                  Starting location
                </label>

                <div className="flex items-center bg-[#0a1525] border border-white/10 rounded-xl px-4">
                  <MapPin className="text-emerald-400" size={19} />

                  <input
                    value={origin}
                    onChange={(e) => setOrigin(e.target.value)}
                    placeholder="Enter starting location"
                    className="w-full bg-transparent outline-none px-3 py-4 text-white placeholder:text-slate-500"
                  />
                </div>
              </div>

              {/* Destination */}
              <div>
                <label className="text-sm text-slate-300 block mb-2">
                  Destination
                </label>

                <div className="flex items-center bg-[#0a1525] border border-white/10 rounded-xl px-4">
                  <MapPin className="text-rose-400" size={19} />

                  <input
                    value={destination}
                    onChange={(e) => setDestination(e.target.value)}
                    placeholder="Enter destination"
                    className="w-full bg-transparent outline-none px-3 py-4 text-white placeholder:text-slate-500"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-cyan-400 hover:bg-cyan-300 disabled:opacity-50 text-slate-950 font-bold rounded-xl py-4 flex items-center justify-center gap-3 transition"
              >
                {loading ? 'Analyzing...' : 'Analyze Journey'}
                <ArrowRight size={19} />
              </button>

            </form>

            {/* Error Message */}
            {error && (
              <div className="mt-5 p-4 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-300 text-sm">
                {error}
              </div>
            )}

            {/* RESULT SECTION */}
            {result && (
              <div className="mt-5 p-5 rounded-2xl bg-slate-800 border border-cyan-400/20 text-white space-y-5">

                <h3 className="text-xl font-bold text-cyan-300">
                  FogSafe Weather Monitoring
                </h3>

                {/* Route Information */}
                <div className="grid grid-cols-2 gap-3">

                  <div className="bg-white/5 p-4 rounded-xl">
                    <p className="text-slate-400 text-sm">
                      Distance
                    </p>
                    <h2 className="text-2xl font-bold">
                      {result.route?.distance_km ?? 'N/A'} km
                    </h2>
                  </div>

                  <div className="bg-white/5 p-4 rounded-xl">
                    <p className="text-slate-400 text-sm">
                      Travel Time
                    </p>
                    <h2 className="text-2xl font-bold">
                      {result.route?.duration_minutes != null
                        ? Math.round(result.route.duration_minutes) + ' min'
                        : 'N/A'}
                    </h2>
                  </div>

                </div>
                <RouteMap geometry={result.route?.geometry} />
                {/* Overall Risk */}
                <div className="bg-white/5 p-4 rounded-xl">

                  <p className="text-slate-400 text-sm">
                    Overall Route Risk
                  </p>

                  <h2 className="text-2xl font-bold text-emerald-400">
                    {result.route_risk?.average_score ?? 'N/A'}
                  </h2>

                  <p className="text-sm text-slate-300">
                    Maximum segment risk: {result.route_risk?.maximum_segment_score ?? 'N/A'}
                  </p>

                  <p className="text-sm text-slate-300">
                    Assessed segments: {result.route_risk?.assessed_segments ?? 0}
                  </p>

                </div>

                {/* Weather By Segment */}
                <h4 className="font-semibold text-cyan-300">
                  Weather Along Route
                </h4>

                <div className="space-y-3">

                  {(result.segments || []).slice(0, 5).map((segment) => (

                    <div
                      key={segment.segment_id}
                      className="bg-white/5 p-4 rounded-xl"
                    >

                      <div className="flex justify-between mb-3">

                        <span className="font-semibold">
                          Segment {segment.segment_id}
                        </span>

                        <span className="text-emerald-400 font-semibold">
                          {segment.risk?.category ?? 'Unknown'}
                        </span>

                      </div>

                      <div className="grid grid-cols-2 gap-3 text-sm">

                        <p>
                          Temperature:
                          <strong>
                            {' '}{segment.weather?.temperature_c ?? 'N/A'}°C
                          </strong>
                        </p>

                        <p>
                          Visibility:
                          <strong>
                            {' '}
                            {segment.weather?.visibility_m != null
                              ? (segment.weather.visibility_m / 1000).toFixed(2) + ' km'
                              : 'N/A'}
                          </strong>
                        </p>

                        <p>
                          Wind:
                          <strong>
                            {' '}{segment.weather?.wind_speed_ms ?? 'N/A'} m/s
                          </strong>
                        </p>

                        <p>
                          Rain:
                          <strong>
                            {' '}{segment.weather?.precipitation_mm_per_hour ?? 'N/A'} mm/h
                          </strong>
                        </p>

                      </div>

                      <p className="text-xs text-slate-400 mt-3">
                        Risk score: {segment.risk?.score ?? 'N/A'}
                        {' | '}
                        Confidence: {segment.risk?.confidence ?? 'N/A'}
                      </p>

                    </div>

                  ))}

                </div>

                <p className="text-xs text-slate-400">
                  Showing up to 5 route segments. Weather and risk information
                  are based on the backend response.
                </p>

              </div>
            )}

          </div>

          {/* Monitoring Card */}
          <div className="bg-gradient-to-br from-cyan-500/15 to-[#111f32] border border-white/10 rounded-3xl p-7">

            <div className="flex justify-between items-center mb-8">

              <h3 className="font-semibold text-lg">
                FogSafe monitoring
              </h3>

              <CloudFog className="text-cyan-300" size={24} />

            </div>

            <div className="text-center py-8">

              <div className="w-20 h-20 mx-auto rounded-full bg-cyan-400/10 flex items-center justify-center mb-5">
                <ShieldCheck className="text-cyan-300" size={40} />
              </div>

              <h4 className="font-semibold text-lg">
                Ready to analyze
              </h4>

              <p className="text-slate-400 text-sm mt-3 leading-6">
                Enter your journey details to begin
                weather-based route assessment.
              </p>

            </div>

            <div className="border-t border-white/10 pt-5 space-y-4">

              <div className="flex items-center gap-3 text-sm text-slate-300">
                <Cloud size={18} className="text-cyan-300" />
                Weather monitoring
              </div>

              <div className="flex items-center gap-3 text-sm text-slate-300">
                <Eye size={18} className="text-cyan-300" />
                Visibility assessment
              </div>

              <div className="flex items-center gap-3 text-sm text-slate-300">
                <Wind size={18} className="text-cyan-300" />
                Wind conditions
              </div>

              <div className="flex items-center gap-3 text-sm text-slate-300">
                <Thermometer size={18} className="text-cyan-300" />
                Temperature monitoring
              </div>

            </div>

          </div>

        </section>

        {/* How It Works */}
        <section id="how-it-works" className="mt-10 grid md:grid-cols-3 gap-5">

          <div className="bg-[#111f32] border border-white/10 rounded-2xl p-6">
            <MapPin className="text-cyan-300 mb-4" size={25} />
            <h3 className="font-semibold mb-2">
              1. Choose your route
            </h3>
            <p className="text-sm text-slate-400 leading-6">
              Enter your origin and destination.
            </p>
          </div>

          <div className="bg-[#111f32] border border-white/10 rounded-2xl p-6">
            <Cloud className="text-cyan-300 mb-4" size={25} />
            <h3 className="font-semibold mb-2">
              2. Analyze weather
            </h3>
            <p className="text-sm text-slate-400 leading-6">
              Assess weather conditions across route segments.
            </p>
          </div>

          <div className="bg-[#111f32] border border-white/10 rounded-2xl p-6">
            <AlertTriangle className="text-cyan-300 mb-4" size={25} />
            <h3 className="font-semibold mb-2">
              3. Review risk
            </h3>
            <p className="text-sm text-slate-400 leading-6">
              Review estimated weather-related route risks.
            </p>
          </div>

        </section>

      </main>

      {/* Footer */}
      <footer className="border-t border-white/10 mt-16 py-7 text-center text-sm text-slate-500">
        FogSafe © 2026 · Intelligent Winter Commute Protection
      </footer>

    </div>
  )
}

export default App