export function PageSkeleton() {
  return (
    <div className="stack-lg page-enter">
      <div className="skeleton hero-skeleton" />
      <div className="grid cols-4">
        {Array.from({ length: 4 }, (_, index) => <div key={index} className="skeleton card-skeleton" />)}
      </div>
      <div className="grid cols-2">
        <div className="skeleton chart-skeleton" />
        <div className="skeleton chart-skeleton" />
      </div>
    </div>
  );
}
