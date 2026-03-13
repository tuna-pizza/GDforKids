def quadratic_bezier(a, c, b, t):

    return (1-t)**2 * a + 2*(1-t)*t*c + t**2 * b
 
def polyline_to_bezier(points):

    if len(points) < 3:
        return [points]

    curves = []

    pts = [points[0]] + points + [points[-1]]

    for i in range(1, len(pts)-2):

        p0 = pts[i-1]
        p1 = pts[i]
        p2 = pts[i+1]
        p3 = pts[i+2]

        b1 = p1 + (p2 - p0)/6
        b2 = p2 - (p3 - p1)/6

        curves.append((p1, b1, b2, p2))

    return curves
    
def sample_bezier(p0, p1, p2, p3, n=20):

    pts = []

    for i in range(n+1):

        t = i/n

        pt = (
            (1-t)**3 * p0 +
            3*(1-t)**2*t * p1 +
            3*(1-t)*t**2 * p2 +
            t**3 * p3
        )

        pts.append(pt)

    return pts
 
def bezier_points(a, c, b, n=20):

    pts = []

    for i in range(n+1):

        t = i / n
        pts.append(quadratic_bezier(a,c,b,t))

    return pts