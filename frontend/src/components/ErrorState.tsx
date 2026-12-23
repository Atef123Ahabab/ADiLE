interface Props { message: string }
export default function ErrorState({ message }: Props) {
  return (
    <div className="bg-red-900/40 border border-red-700 text-red-200 rounded-lg p-3 text-sm">
      {message}
    </div>
  )
}
