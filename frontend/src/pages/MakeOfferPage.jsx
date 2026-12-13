import { Link, useParams } from 'react-router-dom';
import { PageShell } from '../components/PageShell';

export function MakeOfferPage() {
  const { itemId } = useParams();

  return (
    <PageShell
      title={`Make Offer for Item #${itemId}`}
      subtitle="Choose one or more of your items, a cash amount in TRY, or both (BR-06)."
      operations={['createOffer']}
    >
      <div className="alert alert-notice">
        Payment and delivery are handled by the users outside the platform.
      </div>

      <div className="card">
        <p className="muted">
          Skeleton page for creating a trade/cash offer targeting item <strong>#{itemId}</strong>.
        </p>
        <div className="card-actions">
          <Link to="/offers" className="btn btn-secondary">
            Go to My Offers
          </Link>
        </div>
      </div>
    </PageShell>
  );
}
