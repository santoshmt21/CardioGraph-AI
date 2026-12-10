export default function LoadingIndicator({ text = "Loading…" }) {
  return (
    <div className="flex items-center gap-3 py-5 text-sm text-gray-500" role="status">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-gray-300 border-t-[#635BFF]" />
      {text}
    </div>
  );
}
