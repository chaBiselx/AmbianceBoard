import { afterEach, describe, expect, it, vi } from 'vitest';
import FilterFormHtmlManager from '@/modules/Filter/FilterFormHtmlManager';
import '@/ManagerGeneral';

describe('Manager period filter integration', () => {
    afterEach(() => {
        document.body.innerHTML = '';
        vi.restoreAllMocks();
    });

    it.each(['/manager/dashboard/', '/public/soundboard/stats/'])(
        'submits the selected period once without an inline handler on %s',
        (action) => {
            document.body.innerHTML = `
                <form method="GET" action="${action}" data-filter-form>
                    <select name="periode-chart" id="periode-chart" data-filter-select>
                        <option value="91">91 days</option>
                        <option value="7">7 days</option>
                    </select>
                </form>
            `;
            const form = document.querySelector<HTMLFormElement>('form')!;
            const select = document.querySelector<HTMLSelectElement>('#periode-chart')!;
            const submit = vi.spyOn(form, 'submit').mockImplementation(() => {});

            new FilterFormHtmlManager().init();
            document.dispatchEvent(new Event('DOMContentLoaded'));
            expect(submit).not.toHaveBeenCalled();

            select.value = '7';
            select.dispatchEvent(new Event('change', { bubbles: true }));

            expect(submit).toHaveBeenCalledOnce();
            expect(new FormData(form).get('periode-chart')).toBe('7');
        },
    );
});
