export interface StartPositionStrategy {
    calculate(duration: number, minimum: number, maximum: number): number | null;
}

/**
 * Tire une position entière en secondes entre les bornes, après limitation à la durée.
 * Les stratégies convertissent leurs entrées en secondes avant l'appel; le résultat
 * est fractionnaire à cause du tirage aléatoire. `null` indique une plage invalide.
 */
const calculateRandomValue = (minimum: number, maximum: number, limit: number): number | null => {
    const upperBound = Math.min(limit, Math.max(0, maximum));
    const lowerBound = Math.min(upperBound, Math.max(0, minimum));
    if (!Number.isFinite(lowerBound) || !Number.isFinite(upperBound)) return null;
    return lowerBound + Math.random() * (upperBound - lowerBound);
};

class DisabledStartPositionStrategy implements StartPositionStrategy {
    calculate(): null {
        return null;
    }
}

class PercentageStartPositionStrategy implements StartPositionStrategy {
    private readonly percentageLimit = 80;

    calculate(duration: number, minimum: number, maximum: number): number | null {
        const minimumSeconds = Math.round(duration * minimum / 100);
        const maximumSeconds = Math.round(duration * maximum / 100);
        const limitSeconds = Math.min(Math.round(duration * this.percentageLimit / 100), Math.floor(duration));
        return calculateRandomValue(minimumSeconds, maximumSeconds, limitSeconds);
    }
}

class TimeStartPositionStrategy implements StartPositionStrategy {
    calculate(duration: number, minimum: number, maximum: number): number | null {
        return calculateRandomValue(Math.round(minimum), Math.round(maximum), Math.floor(duration));
    }
}

class StartPositionStrategySelector {
    private static readonly strategies: Record<string, StartPositionStrategy> = {
        DISABLED: new DisabledStartPositionStrategy(),
        PERCENT: new PercentageStartPositionStrategy(),
        TIME: new TimeStartPositionStrategy(),
    };

    static select(mode: string): StartPositionStrategy {
        return this.strategies[mode] ?? this.strategies.DISABLED;
    }
}

export { StartPositionStrategySelector };