import { Link, useParams } from 'react-router-dom';
import { PageShell } from '../components/PageShell';

export function EditItemPage() {
  const { itemId } = useParams();

  return (
    <PageShell
      title={`Edit Item #${itemId}`}
      subtitle="Skeleton page for updating purchase price, purchase date, trade status, or removing an item."
      operations={['updateItem', 'deleteItem']}
    >
      <div className="card">
        <p className="muted">
          Editing collection item <strong>#{itemId}</strong>. The model of an item cannot be
          changed (BR-19); closing for trade or removing is blocked while pending offers exist
          (BR-05, BR-18).
        </p>
        <div className="card-actions">
          <Link to="/collection" className="btn btn-secondary">
            Back to My Collection
          </Link>
        </div>
      </div>
    </PageShell>
  );
}
