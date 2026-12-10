export default function SourceCard({ source }) {
  let url;

  try {
    url = new URL(source.url);
    if (!["https:", "http:"].includes(url.protocol)) return null;
  } catch {
    return null;
  }

  return (
    <a
      className="block break-all rounded-lg border border-gray-200 bg-white p-3 text-indigo-700 hover:bg-violet-50"
      href={url.href}
      target="_blank"
      rel="noreferrer"
    >
      [{source.id}] {source.name}
      <small className="block text-gray-500">{url.hostname}</small>
    </a>
  );
}
