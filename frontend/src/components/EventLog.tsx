type Props = {
  events: string[];
};

const VISIBLE_EVENTS = 12;

export default function EventLog({ events }: Props) {
  const latestEventsFirst = events.slice(-VISIBLE_EVENTS).reverse();

  return (
    <ul className="space-y-1 text-sm text-slate-600">
      {latestEventsFirst.map((event, index) => (
        <li key={events.length - index} className={index === 0 ? "font-medium text-slate-900" : ""}>
          {event}
        </li>
      ))}
    </ul>
  );
}
