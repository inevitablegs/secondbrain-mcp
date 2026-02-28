/**
 * Compact entity card shown in sidebar or detail panel.
 */

import { ENTITY_COLORS } from "../../config/constants";
import type { GraphEntity } from "../../types/graph";

export interface EntityCardProps {
  entity: GraphEntity;
  onClick?: () => void;
}

export default function EntityCard({ entity, onClick }: EntityCardProps) {
  const color = ENTITY_COLORS[entity.type] ?? ENTITY_COLORS.default;

  return (
    <button
      type="button"
      onClick={onClick}
      className="flex w-full items-start gap-3 rounded-lg border border-gray-800 bg-gray-900 p-3 text-left transition-colors hover:border-gray-700"
    >
      <span
        className="mt-0.5 h-3 w-3 flex-shrink-0 rounded-full"
        style={{ backgroundColor: color }}
      />
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-gray-200">
          {entity.name}
        </p>
        <p className="text-xs text-gray-500">{entity.type}</p>
        {entity.description && (
          <p className="mt-1 line-clamp-2 text-xs text-gray-400">
            {entity.description}
          </p>
        )}
      </div>
    </button>
  );
}

export { EntityCard };
