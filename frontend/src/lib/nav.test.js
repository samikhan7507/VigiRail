import { describe, expect, it } from 'vitest';
import { can, navForRole } from './nav';

describe('navigation permissions', () => {
  it('gives operators overview and real data', () => {
    expect(navForRole('Operator').map((i) => i.path)).toEqual(['/', '/real-data']);
  });

  it('gives engineers telemetry + model + system', () => {
    expect(navForRole('Engineer').map((i) => i.path)).toEqual(['/', '/real-data', '/model', '/system']);
  });

  it('gives inspectors overview + history + reports', () => {
    expect(navForRole('Inspector').map((i) => i.path)).toEqual(['/', '/real-data', '/history', '/reports']);
  });

  it('admins see everything', () => {
    expect(navForRole('Admin')).toHaveLength(6);
  });
});

describe('capability gates', () => {
  it('restricts simulation to admin/engineer', () => {
    expect(can('Engineer', 'simulate')).toBe(true);
    expect(can('Admin', 'simulate')).toBe(true);
    expect(can('Operator', 'simulate')).toBe(false);
    expect(can('Inspector', 'simulate')).toBe(false);
  });

  it('restricts reports to admin/inspector', () => {
    expect(can('Inspector', 'reports')).toBe(true);
    expect(can('Admin', 'reports')).toBe(true);
    expect(can('Engineer', 'reports')).toBe(false);
  });
});
