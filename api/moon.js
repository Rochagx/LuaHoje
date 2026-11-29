// Função serverless da Vercel: chama a Moon Phase API (RapidAPI) no servidor,
// para a chave não ficar exposta no HTML. Configure RAPIDAPI_KEY nas variáveis
// de ambiente do projeto na Vercel.
export default async function handler(req, res) {
  const key = process.env.RAPIDAPI_KEY;
  if (!key) {
    return res.status(500).json({ error: "RAPIDAPI_KEY não configurada" });
  }

  const lat = Number(req.query.lat ?? 51.4768);
  const lon = Number(req.query.lon ?? -0.0004);
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) {
    return res.status(400).json({ error: "lat/lon inválidos" });
  }

  try {
    const response = await fetch(
      `https://moon-phase.p.rapidapi.com/advanced?lat=${lat}&lon=${lon}`,
      { headers: { "X-RapidAPI-Key": key, "X-RapidAPI-Host": "moon-phase.p.rapidapi.com" } },
    );
    const data = await response.json();
    // Os dados da Lua mudam devagar: guarda 10 minutos no cache da Vercel
    res.setHeader("Cache-Control", "s-maxage=600, stale-while-revalidate=3600");
    return res.status(response.status).json(data);
  } catch {
    return res.status(502).json({ error: "Falha ao consultar a Moon Phase API" });
  }
}
